# AMM tick-boundary fee misaccounting (fees credited to the wrong range)

Class: amm
Severity: Medium to High
Tags: amm, concentrated-liquidity

## Root cause

Concentrated-liquidity pools track fee growth per tick range with inside/outside accumulators flipped when price crosses a tick. If the crossing logic flips accumulators in the wrong order, skips a tick on a multi-tick swap, or updates position checkpoints before settling fees, LPs collect fees they never earned or lose fees they did. Variants: fee checkpoint not updated on liquidity increase, burn collecting fees computed after the burn, rounding that always favours the position being closed.

## Detection

- Swap crossing several initialised ticks in one call: are all crossed ticks flipped exactly once?
- Increase liquidity in an existing position: is the fee checkpoint settled first?
- Collect after price leaves and re-enters the range: fees match time-in-range?
- Two identical positions, one touched and one not: same fees?

## PoC sketch

Fork test: two equal LP positions in one range, swaps crossing the tick boundary back and forth, then compare fees collected by each position and against total fees paid by swappers. Show the excess or shortfall in numbers.

## Fix

Settle fees before every position change, flip tick accumulators exactly once per crossing in price order, and keep an invariant test: total fees collected by LPs plus protocol share never exceeds fees paid by swappers.

## Audit checklist

1. Invariant stated and checked after every state change?
2. Cached values cannot drift from live balances/indexes?
3. Transfer and partial-exit paths settle accounting?
4. Fork test shows the excess/shortfall in numbers?
