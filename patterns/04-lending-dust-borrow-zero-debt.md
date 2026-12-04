# Dust borrow records zero debt (scaled-vs-display mismatch)

Class: lending
Severity: High to Critical (free borrows, repeatable)
Tags: rounding, scaled, debt-index, dust, precision

## Root cause

Debt is stored in scaled units (e.g. 6-decimal units for an 18-decimal
token, or `amount * 1e18 / borrowIndex` with a large index) and the
conversion truncates. A borrow below one scaled unit records zero debt
while the tokens still leave the pool. Repeatable: loop the dust borrow
to extract unbounded funds, or erase debt with dust repays.

## Detection

- Grep: debt storage divided by a scale (`/ 1e12`, `/ borrowIndex`,
  `mulDiv` with down-rounding on the debt side); missing minimum-borrow
  or zero-debt check after borrow.
- Manual: find where internal (scaled) units meet display (token) units.
  Compute the smallest borrow that records non-zero debt. Test one wei
  below it.

## PoC sketch

```solidity
lending.supply(1_000 ether);
for (uint256 i = 0; i < 100; i++) lending.borrow(1e12 - 1);
assertEq(lending.debtOf(user), 0);          // zero debt
assertGt(token.balanceOf(user), startBal);  // free funds extracted
```

Also test the mirror: dust repay loop erasing more debt than repaid.

## Fix

Store debt at full token precision, enforce a minimum borrow above one
scaled unit, and round debt conversions in the protocol's favor (up for
debt owed, down for collateral credited) — consistently.

## Audit checklist

1. Identify every scaled/display conversion; note rounding direction.
2. Boundary-test: amount = scale ± 1, amount = 1 wei, first borrow.
3. Loop dust operations N times; one wei is noise, N wei risk-free is a
   finding.
4. Check interest accrual on dust positions over short intervals.

## References

- Aave/Compound scaled-balance (aToken/debtToken) accounting docs.
- Disclosed reports on scaled-vs-display rounding in lending markets.
