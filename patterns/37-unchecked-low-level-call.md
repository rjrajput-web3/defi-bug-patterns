# Unchecked low-level call return value (failed transfer recorded as paid)

Class: external-calls
Severity: High to Critical (accounting credits a payment that never moved)
Tags: call, send, transfer, return-value, silent-failure, accounting

## Root cause

Solidity low-level calls (`.call`, `.send`, `delegatecall`) do not
revert when the callee fails — they return `false`. Code that
ignores that boolean, or checks it only on one of several paths,
records the payment as done while the ETH or tokens never moved.
The classic shape: a withdraw function zeroes the user's balance,
fires `payable(user).call{value: amount}("")`, ignores the result,
and emits a success event. A recipient whose fallback reverts (or
runs out of gas) loses the withdrawal permanently, and in pooled
designs the phantom payment lets accounting drift until later
withdrawers find the pool short. The same shape with ERC-20
`transfer`/`transferFrom` on non-reverting tokens (USDT-style
returns, or tokens returning false) credits deposits that never
arrived.

## Detection

- Grep: `.call{`, `.call(`, `.send(`, `delegatecall` — is the
  returned `(bool success, ...)` assigned and required?
  `(bool ok,) = ...; require(ok)` is the safe shape; a bare
  statement or `if (ok) {}` with no else is the bug.
- Grep: `transfer(` / `transferFrom(` on raw IERC20 without
  SafeERC20, especially where the token is user-supplied or a
  known false-returning token.
- Manual: what happens to state (balance zeroed, debt cleared,
  order marked filled) when the call fails? If state already
  moved and there is no rollback or retry path, impact is real.
- Check batch/payout loops: one failed call silently skipped
  while the batch is marked complete.

## PoC sketch

```solidity
// 1. Attacker/victim contract whose receive() reverts deposits
//    and requests a withdrawal.
// 2. Vault zeroes the balance, low-level call fails silently.
// 3. Assert: balance == 0, ETH received == 0, no retry possible.
// Control: a normal EOA withdraws fine; with require(ok) the
// reverting withdrawal reverts whole and balance is restored.
```

## Fix

Check every low-level return: `(bool ok, ) = target.call{...}("");
require(ok, "call failed");` — or use OpenZeppelin `Address`
helpers / SafeERC20 for tokens. Update state only in a way that
rolls back on failure (checks-effects-interactions with a revert
on failed interaction). For batch payouts, record per-item
success and leave failed items claimable instead of marking the
batch done.

## Audit checklist

1. Every `.call`/`.send`/`delegatecall` return value checked?
2. Raw ERC-20 transfer/transferFrom wrapped in SafeERC20?
3. State changes roll back when the external call fails?
4. Failed batch items remain claimable, not silently dropped?
5. Reverting-receiver test in the suite (withdraw to a contract
   whose receive() reverts)?
6. Events emitted only after confirmed success?

## References

- Solidity docs on low-level calls returning false instead of
  reverting; SWC-104 (unchecked call return value); SafeERC20 /
  Address library guidance from OpenZeppelin.
