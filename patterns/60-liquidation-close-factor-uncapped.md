# Liquidation close factor / bonus uncapped (whole position seized)

Class: lending
Severity: Medium to High
Tags: liquidation, close-factor, bonus, seize, health-factor

## Root cause

Liquidation is meant to restore health, not confiscate the
position: repay at most a close factor (e.g. 50%) of debt and
seize collateral plus a bounded bonus. When the cap is missing,
computed on the wrong base, or the bonus applies to the full
collateral balance, a marginally unhealthy position loses
everything to the first liquidator. Self-liquidation through a
second account turns the excess bonus into pure profit.

## Detection

- Find the repay cap: closeFactor * debt, enforced on the amount
  actually repaid, or only on a requested parameter?
- Bonus base: seized = repaid * (1 + bonus), capped at collateral,
  or bonus applied to total collateral?
- Dust/edge: position just below health 1.0, how much can one
  liquidation take? Compare with the documented close factor.
- Does liquidation stop once health is restored (post-check), or
  keep seizing in the same call?

## PoC sketch

```solidity
// Position at health 0.99, debt 100, collateral 150.
// Liquidate with repay = 100 (full debt).
// Assert: seized >> 50% close-factor bound; borrower left with ~0.
```

## Fix

Cap repay at closeFactor * debt inside the contract (not the
caller), compute seize from repaid amount plus bounded bonus,
cap at collateral, and re-check health after. Document the
numbers and test the marginal-health case.

## Audit checklist

1. Close factor enforced on actual repaid amount?
2. Bonus computed on repaid value, capped, not on all collateral?
3. Marginal position loses only the bounded slice?
4. Self-liquidation cannot extract more than the intended bonus?
