# Single-pool spot price used as lending collateral price

Class: lending
Severity: Critical (full drain)
Tags: oracle, spot-price, amm, manipulation, flash-loan

## Root cause

The lending market prices collateral from a single AMM pool's spot price
(`reserve0/reserve1`, `getReserves`, or a same-block `slot0` read). An
attacker flash-loans, dumps into the pool to crash the price, borrows
against inflated collateral value (or liquidates victims cheaply), then
buys back — the pool's own tokens are the ammunition and the trade is
self-financing within one transaction.

## Detection

- Grep: `getReserves`, `slot0`, `reserve0 / reserve1`, `price0Cumulative`
  misuse, any price read from a pool the attacker can trade against in
  the same block.
- Manual: for every price source ask: can the caller move this number
  within the same transaction, and is the cost recoverable? Check pool
  depth vs borrow caps — shallow pool + high caps = drain.

## PoC sketch

```solidity
// Fork test: flash-loan, swap to move spot -90%, borrow max against
// mispriced collateral, swap back, repay loan. Assert attacker profit > 0
// and pool left with bad debt.
```

Use a fork of the real pool state; mock pools understate depth effects.

## Fix

Use a manipulation-resistant oracle: Chainlink (with staleness and
deviation checks) or a properly windowed TWAP with enough observations
and liquidity. Add borrow caps per collateral and circuit breakers on
large price moves.

## Audit checklist

1. Inventory every price read; classify spot vs TWAP vs external feed.
2. For TWAPs: window length, observation count, empty-tick behavior.
3. Compare pool TVL to maximum extractable borrow at manipulated price.
4. Test with a fork PoC, not just arithmetic on paper.

## References

- Uniswap V3 TWAP/oracle documentation and manipulation analyses.
- Chainlink data-feed integration best practices.
