# Lending kink-rate manipulation (utilisation pushed over the kink to spike borrow rates)

Class: lending
Severity: Medium to High
Tags: lending, interest-rate, kink, utilisation, flash-loan

## Root cause

The borrow rate jumps steeply past a utilisation kink, and
utilisation is computed from balances an attacker can move
cheaply: a flash-loaned deposit-and-borrow, a large temporary
withdrawal of supplied liquidity, or a donation that skews the
denominator. Pushing utilisation over the kink for a few
blocks spikes the rate every borrower accrues at, forces
liquidations at the inflated debt, or lets the attacker earn
the spiked supply rate on their own deposit while honest
borrowers pay it. Variants: rate updated only on interaction,
so the spike persists until someone pokes the market; kink
parameters set so normal whale activity crosses it routinely.

## Detection

- How is utilisation computed, and which balances in the
  formula can one actor move within a block or a few blocks?
- What does it cost to hold utilisation above the kink for
  N blocks versus what borrowers accrue or liquidations pay?
- Fork test: flash-borrow or whale-move utilisation over the
  kink, accrue, and measure a passive borrower's debt growth
  and any liquidation that becomes profitable only because of
  the spike.

## PoC sketch

Fork test: market at 80% utilisation, kink at 90%. Attacker
temporarily withdraws supply (or borrows against flash-loaned
collateral) to reach 97%, waits the accrual window, exits.
Passive borrower debt grows X% more than baseline, or a
position liquidates that was healthy at the honest rate.

## Fix

Smooth the rate curve so crossing the kink is not a cliff,
compute utilisation from time-weighted or capped balances,
accrue on a schedule attackers cannot stretch, and bound the
per-block rate change. Simulate whale and flash-loan moves
against the chosen parameters before launch.

## Audit checklist

1. Utilisation inputs movable by one actor in one block?
2. Rate cliff at the kink, or a smooth curve?
3. Cost to hold the spike vs borrower/liquidation payoff?
4. Accrual timing cannot be stretched by inaction?
