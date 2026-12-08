# Cross-function reentrancy via shared state

Class: reentrancy
Severity: High to Critical (double-spend of balances, drained pool)
Tags: reentrancy, cross-function, shared-state, guard-scope, checks-effects-interactions

## Root cause

The reentrancy guard (or the checks-effects-interactions ordering)
covers only one function, while a second function reads and writes
the same shared balance, allowance, or claim state. An attacker
re-enters through the second function during an external call made
by the first: the first function has not yet updated the shared
state, so the second function sees the pre-call balance and pays
out, credits, or unlocks a second time. The classic shape is
`withdraw()` guarded with `nonReentrant` while `claimRewards()`,
`transferShares()`, or `emergencyWithdraw()` touches the same
`balances[msg.sender]` without a guard — or the reverse. A guard
that lives on one entry point is not a guard on the state; every
function that reads or writes the shared state is an entry point
for the same attack.

## Detection

- Grep: all functions that read/write the same balance/claim
  mapping; check which carry `nonReentrant` (or an equivalent
  transient-storage lock). Any unguarded reader/writer that is
  reachable during another function's external call is a hole.
- Manual: trace every external call (`call`, token transfer,
  hook, callback) and list which state reads happen after it in
  ANY function, not just the one making the call.
- Check: is the guard a single boolean on one function, or a
  contract-wide lock? Does a `view` helper used mid-flow read
  state that an unguarded function can change?

## PoC sketch

```solidity
// 1. Attacker deposits N, then calls withdraw() which sends ETH
//    via a fallback that re-enters claimRewards() (unguarded).
// 2. claimRewards() reads balances[attacker] before withdraw()
//    zeroes it, and pays the pending reward a second time.
// 3. Assert the attacker receives withdraw + reward twice for
//    one deposit (or the shared balance goes negative / underflows
//    the accounting).
```

Control: same flow with the guard (or the state update) applied to
every function touching the shared balance must revert the
re-entered call, and the total paid out must equal exactly one
withdraw + one reward.

## Fix

Put the guard on every entry point that reads or writes the shared
state, or use a single contract-wide transient lock taken by all of
them; better still, update all shared state before any external
call in every function (checks-effects-interactions everywhere,
not just in the "main" function). Keep one canonical balance-update
helper used by all functions so a new entry point cannot silently
skip the ordering. Never add a new withdraw/claim path without
auditing the guard coverage of the state it touches.

## Audit checklist

1. Which functions read/write each shared balance mapping?
2. Is the guard on all of them, or only on one?
3. Does any external call happen before a shared-state update in
   any function?
4. Is there a second withdraw/claim/exit path (emergency, admin,
   migration) with weaker guarding?
5. Does a helper or view function expose state mid-flow that an
   unguarded function can change?
6. Re-entry tested across function pairs, not just the same
   function twice?

## References

- Cross-function reentrancy in audit reports (shared-state
  re-entry through a second entry point); OpenZeppelin
  ReentrancyGuard docs on guarding every external-call path.
