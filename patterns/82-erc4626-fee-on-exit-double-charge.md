# ERC-4626 fee-on-exit double charge (fee taken in shares and again in assets)

Class: vault-accounting
Severity: Medium to High
Tags: erc4626, vault, fee, withdraw, redeem

## Root cause

A vault charges its exit fee twice on one path. `redeem`
burns shares for the gross asset amount, deducts the fee from
the assets sent, and also leaves the fee portion of shares
unburned or re-mints fee shares to the treasury, so the same
fee is collected in both units. Variants: `previewRedeem`
quotes net of fee while `redeem` deducts again, so integrators
and users are quoted one number and settled another; the fee
is charged on `withdraw` (asset-denominated) at the share
price and again as a percentage of assets; fee shares are
minted on top of a share supply that already priced the fee
in, diluting holders a second time.

## Detection

- Trace one exit in both units: shares burned, assets sent,
  fee shares minted, treasury balance change. The four numbers
  must reconcile to exactly one fee.
- Compare `previewWithdraw`/`previewRedeem` against actual
  settlement for the same state; a preview that already nets
  the fee plus a settlement that nets it again is the tell.
- Fork test: deposit, warp past any lock, redeem all, and
  check user + treasury + vault balances sum to the deposit
  plus yield, with the fee appearing once.

## PoC sketch

Unit test: 1,000 assets deposited, 1% exit fee, no yield.
Redeem all shares. User receives 980 and treasury gains 20
(or 10 in assets plus fee shares worth 10) instead of user
990 / treasury 10. Show the four balance deltas.

## Fix

Charge the fee in exactly one unit on exactly one path, make
previews quote the same net number settlement pays, and add a
conservation test: user + treasury + remaining vault value is
invariant across an exit.

## Audit checklist

1. Fee collected once, in one unit, on withdraw and redeem?
2. Preview functions quote the settled net amount?
3. Fee-share minting does not dilute holders a second time?
4. Conservation invariant tested across a full exit?
