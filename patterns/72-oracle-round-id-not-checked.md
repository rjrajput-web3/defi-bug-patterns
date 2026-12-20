# Oracle round id not checked (incomplete round accepted as final)

Class: oracle
Severity: Medium to High
Tags: oracle, chainlink

## Root cause

The consumer reads `latestRoundData` and checks the answer and
timestamp, but never checks that `answeredInRound >= roundId`.
During a feed update, an incomplete round can return a stale or
partial answer with a fresh-looking timestamp, and the protocol
prices collateral, liquidations, or mints off a value the feed
itself has not finalised. Variants: round id checked on one
consumer but not another, `getRoundData` with a caller-supplied
old round accepted for pricing, phase id ignored after a feed
migration so round comparisons break.

## Detection

- Grep every `latestRoundData` / `getRoundData` call: are
  roundId, answeredInRound, startedAt, and updatedAt all checked,
  or only the answer?
- Mock a feed returning answeredInRound < roundId with a moved
  answer: does the protocol act on it?
- After a feed migration, does the phase component of roundId
  break the comparison or the stored last-round check?

## PoC sketch

Fork or unit test with a mock aggregator: set an incomplete
round with a manipulated answer, call the pricing path
(borrow/liquidate/mint), and show the protocol transacting at
the unfinalised price.

## Fix

Require `answeredInRound >= roundId`, answer > 0, and
updatedAt within heartbeat, on every consumer. Handle phase
ids explicitly when comparing rounds across feed migrations.

## Audit checklist

1. Every oracle read checks round completeness, not just answer?
2. Caller-supplied round ids rejected for live pricing?
3. Phase-id handling correct after feed migration?
4. Mock-feed test shows the incomplete round rejected?
