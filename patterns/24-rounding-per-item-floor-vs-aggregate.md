# Per-item floor rounding vs aggregate liability

Class: rounding-precision
Severity: Medium to High (undercollateralisation, bricked settlement)
Tags: rounding, floor, batch, aggregate, settlement

## Root cause

A batch operation rounds each item down individually (per-item mint,
per-tranche payout, per-leg settlement) while the aggregate liability is
computed on the unrounded total — or vice versa. Separately rounded-down
mints undercollateralise the series; separately rounded payouts strand
dust that can never settle. The gap grows with item count, so an attacker
splits operations into many small items to maximise the rounding gain.

## Detection

- Grep: loops with per-item division/floor (`amount / n`, `mulDiv` down)
  feeding an aggregate counter; settlement functions requiring exact
  totals.
- Manual: compare sum-of-rounded vs rounded-sum. Ask who keeps the
  difference, and whether splitting into more items changes the total.
  Check terminal settlement: can stranded dust brick the final step?

## PoC sketch

```solidity
// Mint/claim in 1000 dust items vs 1 aggregate item; compare totals.
// Assert per-item path yields more (or strands un-settleable dust).
```

Fuzz item count and sizes; assert aggregate liability always covered.

## Fix

Round once on the aggregate, or carry remainders forward to the next
item (largest-remainder / running-remainder accounting). Ensure terminal
settlement tolerates or sweeps dust explicitly.

## Audit checklist

1. Sum-of-rounded vs rounded-sum compared for every batch path.
2. Splitting attack: does item count change the payout?
3. Dust handling at terminal settlement (bricked or swept?).
4. Pro-rata payouts against a shrinking pool with a fixed denominator
   (later claimants underpaid) — same family, check together.

## References

- Disclosed structured-product/tranche reports on per-item rounding.
