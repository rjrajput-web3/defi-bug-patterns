# Restaking withdrawal queue (queued exit still slashable, or slash evaded by queueing)

Class: staking
Severity: High
Tags: restaking, withdrawal-queue, slashing

## Root cause

Restaking layers queue withdrawals for a delay period so
operators stay slashable after deciding to exit. Two
failure shapes: the queued amount is removed from the
slashable balance at request time, so queueing the moment
misbehaviour is detected evades the slash entirely; or the
queued amount stays slashable but is also counted as
available collateral for new delegations, double-counting
the same stake. Variants: queue entries transferable, so
the slash lands on a buyer; partial withdrawals splitting
one position into slashable and safe halves.

## Detection

- At which step does stake leave the slashable set:
  request, queue maturity, or claim?
- Is queued stake counted in operator weight, delegation
  capacity, or rewards during the delay?
- Fork test: queue a full exit, slash during the delay,
  compare loss borne vs a non-queued staker.

## PoC sketch

Unit test: operator queues 100% exit, slash of 50%
lands during the delay. Show the exiting stake losing 0
(evaded) or the same 100 backing new delegations while
queued (double-counted), with balances at each step.

## Fix

Keep queued stake slashable until claim, exclude it
from delegation capacity and rewards once queued, and
make queue entries non-transferable. Test slash timing
at request, mid-queue, and claim.

## Audit checklist

1. Queued stake slashable until claim?
2. Queued stake excluded from weight/rewards?
3. Queue entries non-transferable?
4. Partial exits cannot split slash exposure?
