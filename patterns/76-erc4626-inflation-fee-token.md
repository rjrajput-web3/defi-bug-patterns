# ERC-4626 inflation via fee token (deposit credited gross, vault receives net)

Class: vault-accounting
Severity: High to Critical
Tags: erc-4626, fee-on-transfer, inflation

## Root cause

The vault mints shares from the deposit amount parameter, but
the underlying is fee-on-transfer, so the vault receives less
than the shares claim. Each deposit inflates share supply
against a smaller real balance; early redeemers exit whole
and the shortfall concentrates on the last holders, who may
find redemption reverting or paying a fraction. Distinct
from first-deposit inflation (pattern 02) and AMM reserve
over-credit (pattern 75): here the mismatch is inside share
pricing itself, so every honest deposit after the attack
also misprices.

## Detection

- Does deposit/mint measure balance-before/after, or trust
  the amount argument when computing shares?
- Is the asset allowlisted to plain ERC-20s, or can a fee
  token be set as the vault asset at deployment?
- Fork test with a mock fee token: deposit, check shares vs
  received balance, redeem in sequence until the vault drains.

## PoC sketch

Unit test with a 10% fee token: attacker and victim each
deposit 100; vault holds 180 but shares claim 200. Attacker
redeems first for ~100 of real balance; victim's redemption
pays ~80 or reverts. Show the numbers, not the narrative.

## Fix

Credit shares only on measured received amount (balance
delta), or reject fee-on-transfer assets at vault creation
with an explicit check. Keep previewDeposit consistent with
the measured model and test deposit/redeem round-trips.

## Audit checklist

1. Shares minted on received amount, not requested amount?
2. Fee/rebasing asset supported or rejected explicitly?
3. preview functions match actual deposit/redeem outcomes?
4. Last redeemer can always exit in tests?
