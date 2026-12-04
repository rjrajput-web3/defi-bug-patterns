# Liquidation validates pre-state only (no post-state health check)

Class: lending
Severity: Medium to High (bonus harvesting, bad debt)
Tags: liquidation, health-factor, bonus, bad-debt

## Root cause

`liquidate()` checks `healthFactor < 1` before acting, seizes collateral
worth `repay * (1 + bonus)`, and never verifies the position improved.
When collateral value / debt < 1 + bonus, each liquidation strictly
worsens health: the liquidator harvests bonuses in slices while the
position rots into bad debt that the protocol socialises.

## Detection

- Grep: `liquidate` functions; check for a health-factor read after the
  seize/repay state changes. Absence is the tell.
- Manual: compute HF before/after for a position with value/debt just
  above 1. If HF can decrease, the pattern is live. Also check close
  factors: partial liquidation caps that let liquidators skim repeatedly.

## PoC sketch

```solidity
// Collateral 100 @ $1, debt 74 (HF 1.014). Price -> $0.79 (HF 0.80).
uint256 hfBefore = lending.healthFactor(user);
liquidator.liquidate(user, 10 ether);       // seize 11 of value
assertLt(lending.healthFactor(user), hfBefore); // worsened
```

Repeat slices until collateral is gone and debt remains (bad debt).

## Fix

Require post-state health to improve (or debt fully closed) before
completing liquidation; cap seizure so HF monotonically improves; sweep
residual bad debt explicitly instead of leaving it in the pool.

## Audit checklist

1. Every liquidation path: pre-check AND post-check present?
2. Test HF monotonicity across price levels and repay sizes.
3. Check self-liquidation and flash-loan-funded liquidation economics.
4. Verify bad-debt handling: who absorbs the shortfall, and is it capped?

## References

- Aave liquidation mechanics and health-factor documentation.
- Disclosed reports on worsening liquidations and bonus harvesting.
