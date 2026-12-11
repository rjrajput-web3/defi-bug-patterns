# Unchecked ERC-20 transfer return value (missing SafeERC20)

Class: token-standards
Severity: High to Critical (silent failed transfers recorded as paid)
Tags: erc20, transfer, return-value, safeerc20, silent-failure

## Root cause

Not every ERC-20 behaves like the spec promises. Some widely used
tokens (USDT is the famous one) return no boolean from `transfer`
or `transferFrom`; others return `false` instead of reverting on
failure. A contract that calls `token.transfer(to, amount)` and
ignores the return value — or calls it on a token whose ABI
returns nothing — treats a failed or never-executed transfer as a
success. The contract then credits the recipient, mints shares,
marks an invoice paid, or releases collateral for tokens that
never moved. The accounting says "paid"; the balance says
otherwise. The gap is worth exactly the amount of the transfer,
every time it is hit.

## Detection

- Grep: `\.transfer\(`, `\.transferFrom\(` — is the return value
  checked, or is the call wrapped in `SafeERC20.safeTransfer` /
  `safeTransferFrom`? Any bare call is a hit.
- Check the token list the contract interacts with: fee-on-transfer
  tokens make it worse (credited amount != received amount), and
  non-standard tokens (no return value) make a raw `transfer`
  call revert at the ABI level on some compilers — or silently
  succeed on others. Know which tokens the target actually uses.
- Manual: trace every place a token moves — deposits, payouts,
  refunds, fee splits, reward claims. For each, ask "if this
  transfer failed and nobody noticed, what does the contract
  believe happened?"

## PoC sketch

```solidity
// 1. Deploy a mock ERC-20 whose transfer returns false (or
//    returns nothing) instead of reverting.
// 2. Call the target's deposit/pay function with that token.
//    Assert the call succeeds and the contract credits the user.
// 3. Assert the token balance of the contract did not change.
//    The contract now owes value it never received.
// Control: the same flow with SafeERC20 reverts on the failed
// transfer, and the credit never happens.
```

## Fix

Use OpenZeppelin `SafeERC20` (`safeTransfer`, `safeTransferFrom`,
`safeIncreaseAllowance`) for every token movement, and never call
a raw `transfer` on an untrusted token. Where the token is
whitelisted and known-standard, still check the boolean explicitly.
For fee-on-transfer tokens, measure the balance delta instead of
trusting the requested amount.

## Audit checklist

1. Every `transfer`/`transferFrom` checked or SafeERC20-wrapped?
2. Non-standard tokens (no return value) in scope?
3. Fee-on-transfer tokens handled by balance delta?
4. Credit/mint happens only after a verified transfer?
5. Allowance changes use safeIncreaseAllowance / safeDecreaseAllowance?
6. Failed-transfer path tested with a false-returning mock?

## References

- OpenZeppelin SafeERC20 (handles non-standard return values);
  USDT's missing return value is the canonical example; recurring
  audit findings on silent failed transfers credited as paid.
