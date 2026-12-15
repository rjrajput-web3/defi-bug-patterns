# Tokens locked in contract with no rescue path

Class: vault-accounting
Severity: Medium to High
Tags: locked-funds, rescue, sweep, accounting, surplus, donation

## Root cause

Tokens can enter the contract (direct transfers, fee-on-transfer
leftovers, rounding dust, airdrops, mistaken deposits) but no
function can ever move the surplus out. Accounting tracks only
recorded deposits, so anything above the tracked total is stranded
forever. The mirror image is just as bad: a rescue function exists
but can sweep tracked user funds too, turning an ops tool into a
rug lever.

## Detection

- Compare balance vs tracked liabilities: is there a surplus state,
  and who (if anyone) can claim it?
- Enumerate every token-moving function: can each token the contract
  may hold actually leave, including non-standard ones?
- If a rescue/sweep exists, check its guard: surplus-only
  (balance minus liabilities), timelocked, multisig, or one EOA?
- Migration/upgrade paths: does the new implementation inherit the
  stranded balance, or is it abandoned in the old contract?

## PoC sketch

```solidity
// Transfer tokens directly to the contract (no deposit call).
// Try every withdrawal/rescue path as user and as owner.
// Assert: surplus balance is unmovable (locked) — or, mirror case,
// owner sweep moves tracked user funds too (over-broad rescue).
```

## Fix

Add a surplus-only rescue: sweepable amount is capped at
balance minus tracked liabilities, gated by multisig and ideally a
timelock, with events. Or account for donations explicitly so
surplus accrues to users by design. Never ship an uncapped sweep.

## Audit checklist

1. Surplus state reachable, and is it movable by anyone?
2. Rescue capped at surplus, not total balance?
3. Rescue gated (multisig/timelock) and evented?
4. Upgrade/migration path carries stranded balances?
