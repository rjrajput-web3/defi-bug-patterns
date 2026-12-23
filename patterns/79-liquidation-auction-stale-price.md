# Liquidation auction priced on a stale start price (collateral sold below market)

Class: lending
Severity: High
Tags: lending, liquidation, auction, oracle

## Root cause

Dutch-auction liquidations start at a price set when the
auction opens and decay over time. If the start price comes
from a cached oracle read, a TWAP window that ended before a
crash, or a keeper-supplied value with no freshness check,
the auction can open already below market and the first
bidder takes collateral at a discount the protocol never
intended, with the shortfall socialised as bad debt.
Variants: auction restarted after a failed round reuses the
old start price; decay schedule longer than the oracle
heartbeat, so late fills price off ancient data.

## Detection

- Where does the auction start price come from, and what
  freshness bound is enforced at open and at fill?
- Can an auction be opened, left idle through a price move,
  then filled at the stale schedule? Who can restart it?
- Fork test: move the oracle after auction open, fill, and
  compare proceeds against a fresh-price liquidation.

## PoC sketch

Unit test: collateral worth 100 at open, market falls to
60, auction schedule still implies 90 at fill time (or the
reverse for an overpriced start that never fills). Show
proceeds, remaining debt, and bad debt created.

## Fix

Bind the start price to a fresh oracle read with a
heartbeat check at open, cap auction duration inside that
heartbeat, and re-price or cancel on restart. Test fills
after oracle moves in both directions.

## Audit checklist

1. Start price freshness checked at open and fill?
2. Auction duration inside oracle heartbeat?
3. Restart re-prices instead of reusing stale schedule?
4. Keeper cannot supply or delay the start price?
