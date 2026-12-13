# Price-feed heartbeat ignored (staleness window wider than the feed)

Class: oracle
Severity: High (liquidations/borrows priced on a feed that stopped updating)
Tags: oracle, chainlink, heartbeat, staleness, updatedAt, deviation

## Root cause

Every Chainlink-style feed has a heartbeat: the maximum time between
updates. Code that checks `updatedAt` against a generic window (24h,
7 days) instead of the feed's actual heartbeat (often 1h or less for
major pairs, longer for exotic ones) accepts prices long after the
feed has effectively died. A halted or depegged asset keeps its last
price, so borrows and liquidations execute at a fiction.

## Detection

- Grep staleness constants (`MAX_STALENESS`, `3600`, `86400`): are
  they per-feed, or one global number for every pair?
- Compare each constant with the feed's documented heartbeat and
  deviation threshold; flag windows wider than heartbeat x2.
- Check `answeredInRound >= roundId` and `answer > 0` alongside the
  time check; a fresh timestamp with a stale round still lies.
- Look for fallback logic that silently reuses the last price on
  feed failure instead of pausing.

## PoC sketch

```solidity
// Mock feed: updatedAt = now - 6h, heartbeat = 1h, code allows 24h.
// Borrow against collateral at the stale (higher) price; assert success.
// Control: per-feed heartbeat check reverts the borrow.
```

## Fix

Store heartbeat per feed, require `block.timestamp - updatedAt <=
heartbeat` (small grace only), validate round completeness and
positive answer, and pause pricing-dependent actions on failure.

## Audit checklist

1. Staleness window set per feed from its real heartbeat?
2. Round completeness and answer sanity checked, not just time?
3. Feed failure pauses instead of reusing last price?
4. Test with a feed silent past heartbeat but inside the old window?
