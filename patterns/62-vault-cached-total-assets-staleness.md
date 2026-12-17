# Vault cached totalAssets goes stale (shares priced on old balance)

Class: vault-accounting
Severity: High
Tags: vault, totalassets, cache, share-price, erc-4626

## Root cause

Some vaults cache totalAssets in storage and refresh it only on
deposit/withdraw (or on a keeper call) to save gas or to smooth
yield. Between refreshes the real balance moves: yield accrues,
a strategy reports a loss, tokens are donated, or a fee is taken.
Deposits and redemptions in that window price shares off the
stale number. Deposit after unbooked yield and you buy shares
cheap, diluting existing holders. Redeem after an unbooked loss
and you exit at the old price, leaving the loss with whoever
stays. Whoever can time or trigger the refresh captures the gap.

## Detection

- Find totalAssets(): does it read balanceOf / strategy value
  live, or return a stored variable? If stored, list every writer
  and when each runs.
- Are there balance-changing paths that do not refresh the cache:
  harvest, strategy report, fee collection, direct transfer in,
  slashing or loss events?
- Can an outsider force a refresh (public update function) right
  after their own deposit, booking yield into their shares?
- Preview functions vs execution: previews using live balance
  while execution uses cache (or the reverse) is the same bug
  wearing a different hat; compare with pattern 54.

## PoC sketch

```solidity
// Vault cached totalAssets = 1000, real balance = 1000, supply 1000.
// Strategy gains 200 (real 1200), cache still 1000.
// Attacker deposits 1000 -> mints 1000 shares at stale price.
// Refresh cache -> totalAssets 2200, supply 2000.
// Attacker redeems 1000 shares -> 1100. Profit 100 from holders.
```

## Fix

Price shares from live, verifiable asset value, or refresh the
cache atomically inside every balance-changing path including
deposit and redeem themselves (refresh before pricing, not
after). If smoothing is intended, bound the staleness window and
the maximum drift, and document who may refresh.

## Audit checklist

1. totalAssets live or cached? Every cache writer listed?
2. Yield/loss/fee/donation paths refresh before next pricing?
3. Deposit/redeem refresh-then-price, never price-then-refresh?
4. Public refresh cannot be timed to book value into own shares?
