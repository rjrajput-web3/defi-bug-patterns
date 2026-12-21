# Fee-on-transfer token in an AMM pair (reserves credited with the requested amount)

Class: amm
Severity: High to Critical
Tags: amm, fee-on-transfer, reserves

## Root cause

The pair/router credits reserves with the transfer amount
requested, but a fee-on-transfer (or rebasing-down) token
delivers less. Reserves now overstate the real balance: the
invariant is checked against phantom tokens, later swaps pay
out against reserves that do not exist, and skim/sync either
reverts or quietly socialises the shortfall onto LPs.
Distinct from escrow over-credit (pattern 03): here the
drift compounds inside a live pool and is extractable by
swapping against the inflated reserve side.

## Detection

- Does the router measure balance-before/after (received
  amount) or trust the amount parameter? Check every
  add-liquidity and swap path, including zap helpers.
- Is the token list allowlisted, or can any ERC-20 pair?
  Fee-on-transfer tokens in the wild are the trigger.
- Fork test with a mock fee token: add liquidity, swap both
  directions, compare reserves to actual pair balances.

## PoC sketch

Unit test with a 10% fee token: seed pool, swap the fee
token in, show reserves credited 100 while balance rose 90,
then swap the other asset out against the phantom 10 until
the pool is drained below its real backing.

## Fix

Credit only measured received amounts (balance delta) in
router and pair accounting, or explicitly reject
fee-on-transfer tokens at pair creation. Keep skim/sync
semantics consistent with the chosen model and test both.

## Audit checklist

1. Received amount measured, not requested amount trusted?
2. Fee-on-transfer / rebasing tokens supported or rejected
   explicitly, never silently?
3. Reserves equal real balances after every operation in tests?
4. Zap and multi-hop paths use the same measured accounting?
