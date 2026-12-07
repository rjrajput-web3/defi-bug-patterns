# Token-hook reentrancy (ERC-777 / ERC-1363 callbacks before state update)

Class: reentrancy
Severity: High to Critical (double-spend of deposits, drained vault)
Tags: reentrancy, erc777, erc1363, hooks, callbacks, token-transfer

## Root cause

A vault, bridge, or staking contract accepts an arbitrary ERC-20
and calls `transfer` / `transferFrom` on it, assuming the token is
a plain ERC-20. If the token is ERC-777 (or ERC-1363, or any token
with a transfer hook), the token contract calls back into the
recipient — the attacker — mid-transfer, before the caller has
updated its own balances. The attacker re-enters `deposit` /
`withdraw` / `claim` and the contract reads stale state: the first
deposit is credited twice, a withdrawal is paid twice, or a claim
is collected twice. The classic guard (checks-effects-interactions)
is missing, or the reentrancy guard is only on the outer function
while the hook re-enters a different function that shares the same
balance state (cross-function reentrancy through the hook).

## Detection

- Grep: external token calls (`transfer`, `transferFrom`,
  `safeTransfer`, `transferAndCall`) followed by state updates in
  the same function; missing `nonReentrant` on deposit/withdraw/
  claim entry points.
- Manual: which tokens can this contract interact with — is the
  token address whitelisted to known plain ERC-20s, or can anyone
  pass an ERC-777/hook token? Does any state read happen after an
  external token call?
- Check: is the guard on every function that touches the shared
  balance, or only on the "main" one? Does the contract use
  `safeTransfer` from a library that assumes no callback?

## PoC sketch

```solidity
// 1. Attacker deploys an ERC-777 token whose tokensReceived hook
//    re-enters vault.deposit() with the same amount.
// 2. Attacker calls deposit() once with N tokens.
// 3. Assert the vault credits the attacker 2N shares for N tokens
//    (or withdraw pays twice).
```

Control: same flow with a plain ERC-20 must credit exactly N, and
with the fix (state update before the token call + guard) the
re-entered call must revert or credit nothing extra.

## Fix

Update all internal state before any external token call
(checks-effects-interactions); put `nonReentrant` on every entry
point that reads or writes the shared balance, not just the main
one; whitelist accepted token addresses to known plain ERC-20s
where the design allows it; prefer pull-over-push (let users claim
instead of pushing tokens in a loop). Never assume a token is a
plain ERC-20 unless the address is fixed and verified.

## Audit checklist

1. State updated before every external token call?
2. Guard on all functions sharing the balance, not just one?
3. Token address user-supplied or whitelisted/fixed?
4. ERC-777 / ERC-1363 / hook tokens possible in this flow?
5. Push pattern (loop sending tokens) or pull pattern?
6. Hook re-entry tested with a malicious token in the PoC suite?

## References

- ERC-777 `tokensReceived` hook reentrancy (Uniswap / imBTC style
  findings); cross-function reentrancy through token callbacks in
  audit reports.
