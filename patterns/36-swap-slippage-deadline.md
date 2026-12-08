# Swap slippage / deadline not enforced (attacker sets the price)

Class: amm
Severity: Medium to High (sandwich / MEV extraction, user funds lost to bad execution)
Tags: amm, swap, slippage, deadline, mev, sandwich, frontrunning

## Root cause

A swap, mint, or redeem function takes no `amountOutMin` (or
accepts it but never checks it), or takes a `deadline` that is
never compared against `block.timestamp`. The caller therefore
executes at whatever price the pool currently quotes — including
a price moved by a frontrunning transaction in the same block.
An attacker (or MEV searcher) sandwiches the victim: buy before
the victim's swap to push the price up, let the victim execute at
the worse price with no floor, then sell after for a profit taken
straight from the victim's output. The same missing deadline lets
a signed transaction sit in the mempool and execute hours later
at a stale, manipulated price. The contract treats "the caller
asked for a swap" as consent to any execution price.

## Detection

- Grep: swap/mint/redeem entry points for `amountOutMin`,
  `minAmountOut`, `deadline` parameters — and whether the values
  are actually compared (`require(amountOut >= amountOutMin)`,
  `require(block.timestamp <= deadline)`). A parameter that is
  accepted and ignored is the bug.
- Manual: can a caller pass `amountOutMin = 0` and still execute?
  Is there a router or helper that hardcodes the minimum to 0?
  Does the UI set a deadline the contract never reads?
- Check: does an internal swap helper (used by deposit/zap/
  rebalance flows) skip the check that the public swap enforces?

## PoC sketch

```solidity
// 1. Victim submits swap(A -> B) with no effective minimum.
// 2. Attacker frontruns with a large buy of B, moving the price.
// 3. Victim's swap executes at the moved price; assert the
//    victim receives far less B than the pre-attack quote.
// 4. Attacker backruns, selling B at a profit funded by the
//    victim's loss.
```

Control: with `amountOutMin` enforced, the victim's swap reverts
when the price moves past the floor, and the sandwich yields
nothing; with a deadline enforced, a delayed execution reverts
instead of filling at a stale price.

## Fix

Require `amountOutMin` on every swap/mint/redeem path and enforce
it (`require(amountOut >= amountOutMin)`); require and enforce a
`deadline` (`require(block.timestamp <= deadline)`). Never default
the minimum to 0 in helpers, routers, or zap flows — internal
callers must pass an explicit floor computed from the same quote
the user saw. Document the expected slippage and let the caller,
not the contract, choose the tolerance.

## Audit checklist

1. Does every swap/mint/redeem path take and enforce an
   amountOutMin?
2. Is a deadline parameter present and actually enforced?
3. Can amountOutMin = 0 execute (hardcoded 0 in a helper/router)?
4. Do internal zap/deposit flows bypass the public swap's checks?
5. Is the floor computed from a fresh quote, or a stale cached one?
6. Sandwich tested: does a frontrun price move revert the swap?

## References

- Uniswap V2/V3 `amountOutMin` and `deadline` enforcement;
  sandwich-attack write-ups where missing slippage floors let
  MEV extract value from unprotected swaps.
