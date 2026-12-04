# Stale oracle price accepted without freshness checks

Class: oracle
Severity: High (mispriced borrows/liquidations)
Tags: oracle, chainlink, staleness, heartbeat

## Root cause

The contract reads `latestRoundData()` (or equivalent) and uses the
answer without checking `updatedAt` against the feed's heartbeat,
`answeredInRound >= roundId`, or `answer > 0`. When the feed stalls
(sequencer down, network congestion, deprecated feed), the protocol keeps
transacting at an old price: borrows against crashed collateral,
liquidations at wrong values, mints at stale rates.

## Detection

- Grep: `latestRoundData`, `latestAnswer` (deprecated), missing
  `updatedAt`/`answeredInRound` checks; no L2 sequencer uptime check
  where applicable.
- Manual: what happens on each failure mode — stale, negative, zero,
  incomplete round? Is there a max-staleness constant, and does it match
  the feed's actual heartbeat?

## PoC sketch

```solidity
oracle.setPriceStale(crashedPrice, 7 days); // or mock round data
// Borrow against collateral at the stale (high) price; assert the
// position is undercollateralised at the real price.
```

Use a mock aggregator to control round fields precisely.

## Fix

Validate every read: `answer > 0`, `updatedAt` within heartbeat +
buffer, `answeredInRound >= roundId`. On L2s, check sequencer uptime
with a grace period. Revert (or pause the affected function) on stale
data instead of transacting.

## Audit checklist

1. All four round-data validations present on every feed read?
2. Staleness bound matches each feed's heartbeat (they differ per pair).
3. L2 sequencer check where the deployment needs it.
4. Behavior on revert: does one stale feed brick unrelated functions?

## References

- Chainlink data-feed integration docs (round validation, sequencer).
