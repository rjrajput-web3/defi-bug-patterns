# Share-price donation via skim (excess balance harvested by the next caller)

Class: vault-accounting
Severity: Medium to High
Tags: vault, erc-4626, donation

## Root cause

The vault prices shares from an internal accounting total, but
holds more underlying than that total after a direct transfer
(donation, fee-on-transfer surplus, airdrop, rounding residue).
A permissionless `skim`-style function, or a deposit/withdraw
that syncs to raw balance, lets the next caller harvest the
excess or mint shares against assets they did not deposit.
Variants: skim callable by anyone to any receiver, sync that
reprices shares mid-block for a flash-loaned depositor, excess
counted in totalAssets but not in the share price until skimmed.

## Detection

- Compare raw underlying balance against internal totalAssets
  after a direct transfer. Who can claim the difference, and to
  whom?
- Deposit, donate, skim, withdraw in one sequence: does any
  step let the attacker leave with more than they put in?
- Check whether skim/sync is permissioned, and whether the
  excess should accrue to existing holders instead.

## PoC sketch

Fork test: vault with existing holders, direct-transfer a
donation, call skim as an unrelated account, and show the
excess landing with the caller instead of the holders. Numbers
before and after, per holder.

## Fix

Decide who owns excess balance and encode it: accrue donations
to holders through totalAssets, or restrict skim to governance
with proceeds to holders. Never let a permissionless sync
reprice shares against a balance an attacker just inflated.

## Audit checklist

1. Excess balance (raw minus accounted) has a defined owner?
2. Skim/sync permissioned, receiver constrained?
3. Donate-then-act sequence tested in one block?
4. Fork test shows who gains the excess, in numbers?
