# Zap / add-liquidity slippage not enforced (LP minted at attacker price)

Class: amm
Severity: Medium to High
Tags: zap, liquidity, slippage, lp-mint, sandwich

## Root cause

A zap takes one asset, swaps part of it, and adds both sides as
liquidity in one call. Each leg needs its own bound: minimum swap
output, minimum LP minted, and a deadline. When the zap computes
the swap split from live reserves and passes amountOutMin = 0 (or
derives the minimum from the same manipulated reserves), a
sandwich moves the pool price, the zap swaps and mints at the bad
price, and the attacker unwinds. The user keeps LP worth less
than the deposit; the difference is the attacker's profit. The
same gap appears in remove-liquidity helpers with amountAMin /
amountBMin set to zero.

## Detection

- Grep the zap/router for amountOutMin, amountAMin, amountBMin,
  minLiquidity, deadline. Any hardcoded 0, or a minimum computed
  from getReserves in the same transaction, is the lead.
- Is the minimum a caller parameter the front end actually sets,
  or a constant the contract chooses? Caller-set with a sane
  front-end default is a weaker finding; contract-set zero is not.
- Trace the split: optimal-ratio math from spot reserves with no
  bound on the resulting LP means price movement is fully absorbed
  by the depositor.
- Deadline: type(uint256).max or block.timestamp as deadline
  means a pending transaction can execute at any future price.

## PoC sketch

```solidity
// Pool at fair price, victim zaps 10 ETH expecting ~X LP.
// Attacker front-runs a large swap, victim zap executes with
// amountOutMin = 0, attacker back-runs.
// Assert: LP value < deposit value minus fees by a wide margin;
// same zap with a real minLiquidity reverts instead.
```

## Fix

Require caller-supplied minSwapOut, minLiquidity (and min amounts
on removal) plus a real deadline, enforced inside the contract.
Never derive the minimum from reserves read in the same call.
Front ends quote off-chain and pass the bound in.

## Audit checklist

1. Every swap leg inside the zap bounded by a caller minimum?
2. LP minted checked against a caller minimum, not spot math?
3. Deadline enforced and not block.timestamp / max?
4. Removal path bounded on both assets?
