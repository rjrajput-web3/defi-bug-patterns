# Unchecked oracle answer sign (negative price cast to huge uint)

Class: oracle
Severity: High to Critical
Tags: chainlink, negative-price, cast, int256, uint256, liquidation

## Root cause

Price feeds return a signed answer. Code casts it straight to
uint256 (or divides/multiplies before checking) without requiring
answer > 0. A negative print, which real feeds have produced in
stressed markets, becomes an astronomically large price. Collateral
is suddenly worth everything, debt is worth nothing, or the inverse
lets an attacker liquidate healthy positions for free.

## Detection

- Grep every latestRoundData / latestAnswer consumer: is there an
  explicit answer > 0 check before any cast or arithmetic?
- Check the cast site, not just the read site: a helper may return
  int256 and the caller casts blindly.
- Zero answer too: division by a zero price, or a zero collateral
  value that makes every position liquidatable.

## PoC sketch

```solidity
// Mock feed returns answer = -1 (or 0).
// Borrow against tiny collateral, or liquidate a healthy user.
// Assert: position valued at ~2^256 scale, borrow/liquidation succeeds.
```

## Fix

Require answer > 0 at the single read site, revert otherwise.
Add a sanity band against a second source where value at risk is
high. Test the negative and zero cases explicitly.

## Audit checklist

1. Every feed read checks answer > 0 before cast/arithmetic?
2. Zero-price path cannot divide by zero or mass-liquidate?
3. Negative/zero cases covered by a fork or mock test?
