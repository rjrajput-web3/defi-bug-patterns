# Governance timelock bypass (proposal lifecycle sequencing)

Class: governance
Severity: High to Critical (malicious proposal executes before review)
Tags: governance, timelock, proposal, lifecycle, sequencing, execution

## Root cause

A governance flow lets a proposal move through its lifecycle out of
order: a proposal can be queued and executed in the same block, the
timelock delay is zero or bypassable for some callers, an executed
proposal can be executed again, or a cancelled proposal's queued
timelock action still fires. The common shapes: (a) `execute()` does
not check that the timelock delay has actually elapsed, or reads the
delay from a value the proposer controls; (b) `queue()` and
`execute()` are separate calls with no state machine, so the proposer
queues, waits out the delay off-chain, and executes before voters
can react — or the delay is measured from creation, not from the
vote passing; (c) `cancel()` clears the proposal record but not the
timelock's queued transaction, which still executes; (d) the
executor role (timelock admin) can execute arbitrary calls directly,
so the whole vote is advisory only.

## Detection

- Grep: `queue`, `execute`, `timelock`, `delay`, `eta`,
  `propose`/`vote`/`execute` state transitions.
- Manual: draw the state machine — can a proposal reach `execute`
  without passing through vote-passed, queued, and delay-elapsed?
  Is the delay measured from the vote passing or from creation? Can
  `cancel` leave a queued action live? Who holds the executor role,
  and can it call `execute` without a proposal?
- Check: is `execute` callable twice for the same proposal id? Is
  there a minimum voting period, or can a proposal pass in one block?

## PoC sketch

```solidity
// 1. Attacker proposes a malicious call, votes with borrowed power,
//    and calls queue() then execute() in the same block (or before
//    the delay elapses).
// 2. Assert the malicious call executed while honest voters had no
//    time to vote or veto.
// 3. Variant: queue a proposal, cancel it, then show the queued
//    timelock action still executes.
```

Property/fuzz version: for random lifecycle call orderings, assert
`execute` succeeds only from state (passed, queued, delay elapsed,
not cancelled, not already executed).

## Fix

Enforce a real state machine: propose -> vote (minimum period) ->
queue (only after vote passes) -> delay measured from queue time ->
execute (once, only after delay, only if not cancelled). Make
`cancel` delete the queued timelock action too. Put the executor
role behind the timelock itself, never a single EOA. Add an
emergency veto/pause that the community can trigger inside the
delay window.

## Audit checklist

1. Can execute run before the delay elapses, or in the same block?
2. Delay measured from vote-pass or from creation/queue?
3. Cancel clears the queued timelock action as well?
4. Execute callable twice for one proposal?
5. Minimum voting period, or one-block pass possible?
6. Executor role: timelock itself, or an EOA that can skip voting?

## References

- Compound Governor Bravo / OpenZeppelin Governor + TimelockController
  lifecycle; governance sequencing findings in audit reports
  (execute-before-delay, cancel-does-not-clear-queue).
