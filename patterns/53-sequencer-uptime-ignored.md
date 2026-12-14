# L2 sequencer uptime feed ignored (stale price after sequencer restart)

Class: oracle
Severity: High
Tags: oracle, chainlink, sequencer, l2, uptime, stale

## Root cause

On L2s (Arbitrum, Optimism, Base), Chainlink prices stop updating while the sequencer is down and can be stale the moment it restarts. Protocols that read the price feed without checking the sequencer uptime feed (and a grace period after restart) liquidate or settle against a pre-outage price while the real market has moved.

## Detection

- Identify L2 deployments and every Chainlink feed read.
- Grep for the sequencer uptime feed address / latestRoundData on it: absent = candidate.
- Check the grace period logic after sequencer restart, not just up/down.
- Confirm which actions use the price: liquidations and borrows are the paying paths.

## PoC sketch

```solidity
// Mock sequencer feed: down, then up with startedAt = now.
// Price feed returns pre-outage answer. Assert liquidation
// succeeds at the stale price inside the grace window.
// Control: with uptime check + grace period, it reverts.
```

## Fix

Check the sequencer uptime feed on every L2 price read: revert while down and for a grace period after restart, alongside the usual staleness and deviation checks.

## Audit checklist

1. L2 deployments and feeds inventoried?
2. Sequencer uptime feed checked on every read?
3. Grace period after restart enforced?
4. Liquidation/borrow paths covered, not just views?
