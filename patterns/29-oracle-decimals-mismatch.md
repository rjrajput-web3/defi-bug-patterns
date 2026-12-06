# Oracle decimals mismatch (feed scale assumed, not read)

Class: oracle
Severity: High to Critical (collateral mispriced by 10^10 or more)
Tags: oracle, decimals, scaling, chainlink, price-feed

## Root cause

Price math assumes a feed's decimals (usually 8 for Chainlink USD
feeds) instead of reading `decimals()` from the feed, or mixes two
feeds / a feed and a token with different scales in one formula.
A feed returning 18 decimals used as if it were 8 inflates the price
by 10^10; a token with 6 decimals priced as if 18 deflates it by
10^12. The error is silent — no revert, just a wrong number — and it
flows straight into collateral valuation, liquidation thresholds, and
mint/borrow limits. The same bug appears when a feed is swapped
(ETH/USD 8 decimals replaced by a BTC/USD feed, or a new feed with
different decimals) and the consuming code is never updated.

## Detection

- Grep: hardcoded `1e8`, `10 ** 8`, `/ 1e8`, `* 1e8` near price
  feeds; any formula combining a feed answer with token amounts
  without a decimals-normalisation step.
- Manual: for every feed, list `decimals()` and every token's
  `decimals()`; check each multiplication/division keeps one
  consistent scale. Ask: what breaks if this feed is replaced by one
  with different decimals?
- Check feed-registry / admin-set feed addresses: can an admin point
  a market at a feed with different decimals?

## PoC sketch

```solidity
// 1. Deploy a mock feed returning price P with 18 decimals.
// 2. Point the market at it (or fork with the real feed and a token
//    whose decimals differ from the assumed scale).
// 3. Borrow / mint against 1 unit of collateral.
//    Assert the valued amount equals P * amount at the correct scale.
//    A 10^10 (or 10^12) error shows up as an absurd borrow limit.
```

Property/fuzz version: for random feed decimals (6/8/18) and token
decimals (6/8/18), assert valued collateral equals the exact
mathematical value within 1 unit of the smallest scale.

## Fix

Always read `decimals()` from the feed at use time (or cache it with
a check on feed change); normalise every price to one internal scale
(usually 18) before combining with token amounts; assert the feed's
decimals in the admin setter when a feed address is configured; add
a unit test per supported decimals combination.

## Audit checklist

1. Every price feed: `decimals()` read, not assumed?
2. Every formula: all operands on one scale before combining?
3. Feed address changeable by admin — decimals re-checked on change?
4. Token decimals vs feed decimals vs internal accounting scale listed?
5. Staleness + decimals checked together (a fresh but wrong-scale
   price is still wrong)?
6. Fallback / secondary feed with different decimals?

## References

- Oracle decimal-scaling errors in lending-protocol audits and
  postmortems (collateral over- or under-valued by orders of
  magnitude from an assumed 8-decimal feed).
