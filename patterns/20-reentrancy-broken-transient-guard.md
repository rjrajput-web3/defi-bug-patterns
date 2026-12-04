# Hand-rolled reentrancy guard that reads/writes different slots

Class: reentrancy
Severity: High (guard is a no-op)
Tags: reentrancy, transient-storage, tload, tstore, guard

## Root cause

A hand-written transient-storage guard checks one slot but sets/clears
another (e.g. checks `tload(1)`, sets `tstore(0, 1)`). The checked slot
is never written, so the check always passes and the "guarded" function
reenters freely. The modifier is applied and the assembly looks
plausible — it guards nothing. Same family: guards using a storage slot
that another function overwrites, or locks released before the external
call.

## Detection

- Grep: `tload`/`tstore`, inline-assembly locks, custom `nonReentrant`
  modifiers not from an audited library.
- Manual: read the assembly literally, number by number. List the exact
  slot in the check, the set, and the clear. All three must match. Then
  test reentrancy directly — a guard test that calls the function once
  proves nothing.

## PoC sketch

```solidity
// Malicious receiver reenters the "guarded" send function from receive().
// Assert: second entry succeeds and funds drain despite the modifier.
```

## Fix

Use an audited guard (OpenZeppelin `ReentrancyGuardTransient` /
`ReentrancyGuard`). If hand-rolling, one slot consistently:
check, set, clear the same slot — and unit-test with a reentering
receiver.

## Audit checklist

1. Check/set/clear slots identical? Read the numbers, don't skim.
2. Guard applied to every value-moving entry point, including batch and
   multicall paths?
3. `onlyOwner` does not substitute for a working guard.
4. Direct reentrancy test with a malicious receiver in the suite.

## References

- EIP-1153 transient storage.
- Disclosed reports on incorrect transient-storage guard usage.
