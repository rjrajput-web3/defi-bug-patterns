# Liquidation bonus paid in the wrong asset (bonus priced in debt, seized in collateral)

Class: lending
Severity: Medium to High
Tags: lending, liquidation

## Root cause

The liquidation bonus is computed as a percentage of the repaid
debt, but the seized amount is taken in collateral without
converting through the collateral price, or the conversion uses
the debt asset's decimals for the collateral. When the two assets
differ in price or decimals, the liquidator seizes far more (or
far less) collateral than the bonus intends. Variants: bonus
applied twice, once in the seize amount and once in the health
check; seize capped by collateral balance but not by the
close-factor amount; stale price used for the bonus leg only.

## Detection

- Trace one liquidation in numbers: debt repaid, bonus percent,
  collateral price, decimals of both assets, collateral seized.
  Does seized value equal repaid value times (1 + bonus)?
- Test with collateral priced far from $1 and with 6 vs 18
  decimals; equal-price test assets hide this bug.
- Check every cap: close factor, collateral balance, bonus cap.
  Which one actually binds?

## PoC sketch

Fork test: position with collateral priced at $2,000 and debt in
a $1 stablecoin, liquidate a fixed debt amount, and compare the
USD value seized against repaid times (1 + bonus). Show the
excess in numbers.

## Fix

Convert explicitly: seize amount = repaid value in USD times
(1 + bonus) divided by collateral price, with decimals handled
per asset, then cap by close factor and collateral balance.
Assert seized value in tests with unequal prices and decimals.

## Audit checklist

1. Bonus leg converted through price and decimals, per asset?
2. Caps bind in the right order (close factor, balance, bonus)?
3. Test assets with unequal price/decimals, not only $1/$1?
4. Fork test shows seized vs repaid value in numbers?
