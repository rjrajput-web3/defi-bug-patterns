# Oracle deviation check missing (one bad print reprices everything)

Class: oracle
Severity: High to Critical
Tags: oracle, deviation, circuit-breaker, chainlink, price-feed, sanity

## Root cause

The contract accepts whatever the feed prints, with no sanity bound
against a second source or the last accepted price. A single bad
print — a manipulated pool, a fat-fingered feed update, a depegged
stablecoin leg — instantly reprices collateral, liquidations, and
mints. Freshness checks (heartbeat, sequencer uptime) do not help:
the bad price is fresh, it is just wrong.

## Detection

- Find where the price enters: is there a max-deviation check against
  a secondary feed, a TWAP, or the previous accepted price?
- Check the bounds that do exist: min/max answer clamps set so wide
  they never trigger are decoration, not protection.
- Stablecoin pairs assumed to be exactly 1.0 with no depeg handling
  are the same bug with the deviation check hardcoded away.
- Who can pause on a bad print, and is that path actually wired to
  the price-consuming functions?

## PoC sketch

```solidity
// Mock feed returns a price 50% off market for one round.
// Borrow/liquidate/mint against the bad print in the same block.
// Assert attacker profit > 0 with no staleness involved.
// Control: deviation breaker reverts or falls back to TWAP.
```

## Fix

Cross-check the primary feed against an independent source (second
feed or TWAP) and revert or pause beyond a tight deviation band.
Clamp accepted prices to sane min/max per asset. Never hardcode a
stablecoin at par without a depeg breaker.

## Audit checklist

1. Deviation check against an independent source present?
2. Band tight enough to matter, wide enough for real volatility?
3. Stablecoin legs checked, not assumed at par?
4. Pause path wired to every price consumer?
