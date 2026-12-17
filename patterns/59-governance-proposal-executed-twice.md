# Governance proposal executed twice (no executed flag / queue replay)

Class: governance
Severity: High to Critical
Tags: proposal, execute, replay, timelock, queue, idempotency

## Root cause

Execution marks nothing, or marks it after the external calls, or
the timelock queue entry is not consumed on execute. The same
passed proposal can be executed again: treasury transfers repeat,
parameter changes re-apply, mints happen twice. Variants: execute
callable during the voting window, or a cancelled proposal still
executable because cancel only flips a flag execute never reads.

## Detection

- Trace execute(): is state set to Executed before external calls,
  and does execute require state == Queued/Succeeded exactly?
- Timelock: is the queued transaction hash deleted/consumed on
  execute, or can the same payload be replayed?
- Cancel path: does execute re-check cancelled/defeated state, or
  only the queue timestamp?
- Reentrancy: target call back into execute() mid-execution.

## PoC sketch

```solidity
// Pass and queue a proposal that transfers X from treasury.
// execute() once: balance -X. execute() again with same id.
// Assert: second call succeeds, balance -2X (or mint doubled).
```

## Fix

Checks-effects-interactions: require the exact pre-state, set
Executed and consume the queue entry before any external call,
reentrancy guard on execute. Cancel must make execute revert.

## Audit checklist

1. Executed flag set before external calls, checked on entry?
2. Queue entry consumed, payload replay impossible?
3. Cancelled/defeated proposals revert on execute?
4. Reentrant execute during target call blocked?
