# AMM invariant checked with rounding in the trader's favor

Class: amm
Severity: High to Critical (slow pool drain, one wei at a time)
Tags: amm, invariant, rounding, swap, constant-product

## Root cause

Swap output is computed with rounding up (ceil division), or the
k-invariant check tolerates dust loss (`kAfter >= kBefore - epsilon`,
or compares after rounding both sides). Each dust swap then extracts
a few wei more than the invariant allows. Repeated thousands of times
— often inside one flash-loan-funded loop — the pool bleeds reserves
until LPs are materially undercollateralised.

## Detection

- Grep: `amountOut` formulas with `(a * b + denominator - 1) / denominator`
  (ceil) on the output side; invariant asserts using `>=` on rounded
  values; fee applied after rounding instead of before.
- Manual: which direction does every division round, and who keeps the
  remainder? Pool-favorable is: inputs round up, outputs round down.

## PoC sketch

```solidity
// Loop N dust swaps (amountIn = 1..100 wei) back and forth.
// Assert pool reserve value strictly decreases beyond fee income,
// i.e. k decreases per swap. Scale N until loss is material.
```

Property/fuzz version: for random reserves and amounts, assert
`kAfter >= kBefore` on unrounded math for every swap.

## Fix

Round outputs down and required inputs up (always pool-favorable),
apply fees before rounding, and assert the invariant on exact integer
math without tolerance.

## Audit checklist

1. Every division in swap math: direction and beneficiary noted?
2. Invariant check exact, or with tolerance/rounded operands?
3. Dust swap loop test: does k ever decrease?
4. Fee-on-transfer / rebasing tokens vs reserve accounting?
5. LP share mint/burn rounding direction (same family)?

## References

- Disclosed AMM rounding drains in audit reports (constant-product
  pools rounding outputs up).
