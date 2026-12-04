# TWAP with a single observation is a spot price

Class: oracle
Severity: High (manipulation through empty ticks)
Tags: oracle, twap, uniswap-v3, observation

## Root cause

A Uniswap V3 TWAP computed over a window with only one (or very few)
observations degenerates to the spot price. Worse, in concentrated
liquidity the price can walk through empty ticks at near-zero cost:
with no liquidity in a range, tiny swaps move the tick enormously, so
even a multi-block TWAP can be dragged if the pool is thin.

## Detection

- Grep: `observe`, `consult`, TWAP window parameters; check
  `observationCardinality` and whether the window is enforced.
- Manual: how many observations actually exist in the window on the
  deployed pool? What is the liquidity distribution across ticks the
  price must cross?

## PoC sketch

```solidity
// Fork: read TWAP over the protocol's window, execute small swaps
// through empty tick ranges, re-read TWAP. Assert TWAP moved > X%
// for < Y cost, then transact with the victim at the moved price.
```

## Fix

Enforce a minimum window and observation count; require minimum pool
liquidity/TVL for oracle use; cross-check against an external feed with
a deviation bound; reject prices from pools below a depth threshold.

## Audit checklist

1. Window length vs block time and observation cardinality on-chain.
2. Tick liquidity profile of the oracle pool.
3. Fallback behavior when observations are missing (revert or spot?).
4. Deviation check vs Chainlink/reference price present?

## References

- Uniswap V3 oracle/TWAP documentation and cardinality guidance.
- Research on TWAP manipulation in low-liquidity concentrated pools.
