# Vesting revocation race (claim and revoke settle on different snapshots)

Class: staking
Severity: Medium to High
Tags: staking, vesting

## Root cause

Vesting contracts track released amount against a time-based vested amount, and revocation claws back the unvested remainder. If claim and revoke compute from different snapshots (cached released, live balance, total allocation changed by a top-up), ordering decides who wins: revoke after a claim can claw back already-vested tokens, or a claim in the same block as revocation pays out unvested tokens the revocation meant to recover. Variants: releasable computed on current balance after a donation or top-up, released not updated on partial claim, cliff checked against start time that an admin reset moved.

## Detection

- Do claim and revoke read the same allocation, released, and balance values?
- Top-up or donation into the vesting contract: does releasable grow beyond the schedule?
- Claim, then revoke, then claim again: total paid vs schedule at each timestamp?
- Partial claims: is released incremented by amount paid, or recomputed?

## PoC sketch

Fork test with time travel: vest partially, claim, revoke, and show total received plus clawed back exceeds or falls short of the allocation; or donate/top-up and claim beyond the schedule. Amounts in numbers at each step.

## Fix

Single source of truth: store allocation and released, compute vested from time and allocation only (never live balance), settle released on every claim, and make revoke pay vested-minus-released before clawing back the rest, atomically.

## Audit checklist

1. Invariant stated and checked after every state change?
2. Cached values cannot drift from live balances/indexes?
3. Transfer and partial-exit paths settle accounting?
4. Fork test shows the excess/shortfall in numbers?
