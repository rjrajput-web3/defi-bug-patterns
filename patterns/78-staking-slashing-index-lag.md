# Staking slashing index lag (withdrawals priced before the slash lands)

Class: staking
Severity: High
Tags: staking, slashing, index

## Root cause

Rewards and principal are tracked with a cumulative index,
but a slashing event updates the index lazily (next epoch,
next checkpoint, keeper call). Withdrawals processed in the
lag window are priced on the pre-slash index, so early
exiters leave whole and the slash concentrates on whoever
remains, including users who joined after the offence.
Variants: unstake queue priced at request time but paid
after the slash, or the reverse, letting attackers join
post-slash at pre-slash prices.

## Detection

- When exactly does a slash hit the index relative to
  withdraw/unstake pricing: same transaction, epoch end,
  or a permissionless checkpoint anyone can delay?
- Are queued withdrawals priced at request, at claim, or
  inconsistently between the two?
- Fork test: slash, withdraw before checkpoint, compare
  payout with a withdraw after checkpoint.

## PoC sketch

Unit test: two equal stakers, slash 50% of the pool.
Staker A withdraws in the lag window and receives ~100%;
checkpoint lands; staker B receives ~0-50%. Show both
payouts and the index values at each step.

## Fix

Apply slashing to the index atomically in the slashing
transaction, or freeze withdrawals between offence and
checkpoint. Price queued exits at claim time against the
post-slash index, and test join/exit around a slash.

## Audit checklist

1. Slash and index update atomic, or exits frozen between?
2. Queue pricing point (request vs claim) consistent?
3. Post-slash joiners cannot buy pre-slash prices?
4. Keeper/checkpoint delay cannot be gamed by exiters?
