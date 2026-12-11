# Front-runnable price update (sandwichable oracle / quote)

Class: amm
Severity: High to Critical (value extracted from every trade)
Tags: front-running, sandwich, mev, price-update, slippage, oracle

## Root cause

A contract that updates a price, a quote, or an exchange rate in
one transaction and lets users trade against it in the next —
with no commit step, no delay, and no slippage bound — hands
the ordering to the mempool. An attacker watching the pending
price update buys before it lands and sells after it, or
sandwiches a victim's large trade: buy before the victim (price
up), let the victim's trade push it further, sell after. The
victim's own trade becomes the profit engine. The pattern also
appears in oracles that accept a single-transaction spot price
(see pattern 10), in "update price then allow swaps" admin
flows, and in any quote that is computed from a balance the
attacker can move in the same block. The loss is not a rounding
error: it is the full price move, taken on every trade, by
whoever pays the most for ordering.

## Detection

- Grep: price/rate/quote setters and swap functions — is there a
  delay, a commit-reveal, or a TWAP between the price being set
  and trades executing against it? A same-block set-then-trade
  is the hit.
- Manual: simulate a sandwich — a large victim trade with no
  `amountOutMin` (see pattern 36) against a pool whose price
  the attacker can move first. Ask "can the attacker see this
  trade coming and act before it?" In a public mempool, the
  answer is almost always yes.
- Check admin price updates: an oracle push that anyone can
  trigger, or that takes effect instantly, lets the updater
  (or a front-runner of the updater) pick the execution price.

## PoC sketch

```solidity
// 1. Fork the pool at a known state; record a victim trade with
//    a loose or missing slippage bound.
// 2. Execute attacker buy -> victim trade -> attacker sell in
//    the same block (or across two blocks around a price update).
// 3. Assert attacker profit > 0 and victim received less than
//    the pre-trade quote.
// Control: the same victim trade with a tight amountOutMin
// reverts when sandwiched, and a TWAP/delayed price update
// removes the attacker's edge.
```

## Fix

Enforce per-trade slippage bounds (`amountOutMin`) on every swap,
and never accept a price that can move inside the trade's own
block: use a TWAP or a time-weighted median, add a delay between
price updates and trading against the new price, or batch trades
so ordering inside the batch cannot be exploited. Private
mempools and commit-reveal ordering help, but the contract must
not depend on them.

## Audit checklist

1. Every swap enforces a slippage bound?
2. Price updates take effect with a delay or TWAP?
3. Single-transaction spot price used as a quote anywhere?
4. Admin/oracle price push instantly tradeable?
5. Sandwich simulated on the largest realistic trade?
6. Ordering assumptions documented (public mempool = hostile)?

## References

- Flashbots/MEV literature on sandwich attacks; pattern 10
  (single-DEX spot oracle) and pattern 36 (slippage/deadline
  not enforced) are the two halves of this bug — this pattern
  is the combined front-running exploit.
