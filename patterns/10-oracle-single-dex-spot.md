# Single-DEX spot price as pricing oracle

Class: oracle
Severity: High to Critical (manipulated pricing, fee collapse)
Tags: oracle, spot, dex, manipulation

## Root cause

Fees, mint prices, or exchange rates read a single DEX pool's spot price
in the same transaction they are used. An attacker trades against the
pool to move the price, transacts with the victim protocol at the
manipulated price (fees near zero, assets underpriced), then trades back.
"Official libraries" do not fix a spot read — the price is still
same-block manipulable, and the dump is self-financing.

## Detection

- Grep: `getReserves`, `slot0`, `quote`/`getAmountOut` used as a price
  source; spot reads feeding fees, mint/burn rates, or collateral values.
- Manual: can the caller move this price in the same transaction? What
  does it cost, and is the cost recoverable from the victim transaction?

## PoC sketch

```solidity
// Fork: swap to crash spot -95%, call victim.mint()/borrow() at the
// manipulated price, swap back. Assert attacker profit > 0.
```

Measure manipulation cost vs extractable value at real pool depth.

## Fix

External feed (Chainlink with staleness/deviation checks) or a windowed
TWAP with sufficient observations and liquidity. Bound the impact:
caps, deviation limits vs a reference price, circuit breakers.

## Audit checklist

1. Inventory every price consumer and its source.
2. Same-block manipulability test for each source.
3. Cost-to-manipulate vs value-extractable calculation at real depth.
4. Check secondary uses: fees, liquidation triggers, reward rates.

## References

- Uniswap oracle documentation (TWAP design and limits).
- Chainlink feed integration best practices.
