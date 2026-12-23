# Permit2 allowance expiry not enforced (expired allowance still spendable)

Class: signature
Severity: Medium to High
Tags: permit2, allowance, expiry, signature

## Root cause

Permit2 allowances carry an expiration separate from the
signature deadline. Integrations that check the signature
deadline but ignore the stored allowance expiration (or
read `amount`/`nonce` from the allowance record and skip
`expiration`) let a spender keep pulling tokens after the
owner's chosen expiry, sometimes indefinitely. Variants:
expiry checked on the first spend only and cached;
allowance renewed by a front-run permit resetting expiry
the owner did not intend.

## Detection

- Does the integration use Permit2 AllowanceTransfer and
  check `expiration` on every spend, or only validate the
  original permit signature?
- Is allowance state cached anywhere (session, batch,
  keeper) past its expiry?
- Fork test: grant a short-expiry allowance, warp past
  expiry, spend, and compare with a fresh allowance.

## PoC sketch

Unit test: allowance expires at T, spender pulls at
T+1 through the integration and succeeds. Show the
allowance record, block timestamp, and transfer.

## Fix

Check the stored expiration on every AllowanceTransfer
spend (Permit2 enforces it only when the integration
routes through it correctly), never cache allowance
validity, and test spends either side of expiry.

## Audit checklist

1. Expiration checked on every spend, not just permit?
2. No cached allowance validity past expiry?
3. Signature deadline and allowance expiry both enforced?
4. Renewal cannot extend expiry without owner intent?
