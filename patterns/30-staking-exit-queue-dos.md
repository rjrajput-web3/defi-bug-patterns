# Staking exit-queue DoS (unbounded queue jams withdrawals)

Class: staking
Severity: Medium to High (withdrawals bricked, funds stuck)
Tags: staking, exit-queue, dos, unbounded-loop, griefing

## Root cause

Unstaking pushes an exit request onto a queue that is processed in
order, and processing iterates the queue (or settles requests one by
one) inside a single transaction with no per-call bound. An attacker
fills the queue with dust exits, or a single huge exit ahead of
everyone else never becomes serviceable, and every later withdrawal
runs out of gas before reaching the caller's request — honest users'
funds are stuck until the queue drains, which may never happen. A
related variant: exits are processed strictly FIFO and one insolvent
or under-collateralised request at the head reverts the whole batch,
so nobody behind it can ever exit. A third variant: the queue has no
cap and no expiry, so the operator's settle transaction grows until
it exceeds the block gas limit permanently.

## Detection

- Grep: exit/withdraw queues (`queue`, `pendingExits`, `exitRequests`)
  processed with a `for` loop over the whole array; FIFO settlement
  where one request's revert aborts the batch.
- Manual: how many exits can one transaction process, and what caps
  it? What happens if the head request can never be satisfied? Can
  anyone push dust exits cheaply to grow the queue?
- Check: is there a per-user exit cap, a queue length cap, a
  request expiry, or a way to skip/cancel a stuck head request?

## PoC sketch

```solidity
// 1. Attacker pushes N dust exit requests (N large enough that
//    processing them exceeds the block gas limit).
// 2. Honest user requests an exit, then calls the settle/withdraw
//    function. Assert it reverts (out of gas) or never reaches their
//    request.
// 3. Variant: place one unserviceable request at the head, then show
//    every later exit reverts with it.
```

Property/fuzz version: for random queue states (including a stuck
head and dust spam), assert any single user's exit completes within
one bounded-gas transaction.

## Fix

Bound work per call (process at most K requests, paginate by index);
let users claim their own exit directly instead of FIFO batch
settlement; make the head request skippable or expirable; cap queue
length and minimum exit size so dust spam is uneconomic; never let
one request's revert abort unrelated exits (settle per request, not
per batch).

## Audit checklist

1. Is queue processing bounded per transaction, with pagination?
2. Can one stuck head request block everyone behind it?
3. Dust exits: minimum size / cost vs queue growth?
4. Queue length cap, request expiry, cancel path?
5. Settle gas measured at maximum realistic queue size?
6. Operator-only settle, or can users self-serve their exit?

## References

- Exit-queue griefing in staking/restaking audits (unbounded loops
  and FIFO head-of-line blocking bricking withdrawals).
