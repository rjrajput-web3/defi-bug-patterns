# Deferred claimed-bitmap write (batch claim replay in one call)

Class: reentrancy
Severity: High to Critical (distributor drain)
Tags: merkle, claim, bitmap, batch, replay

## Root cause

A batch claim function verifies the Merkle proof and transfers on EVERY
loop iteration, but only writes the claimed-bitmap when the token
changes or at the last claim. Repeating the same valid claim consecutively
for the same token pays out every iteration while the bit is set once at
the end. The accounting debits the summed amount, so no revert fires —
the theft is of other beneficiaries' allocations. A single call is
required: once the token switches, the bit is set.

## Detection

- Grep: claim loops where payout (`transfer`) is per-iteration but the
  claimed-marking (`_setClaimed`, bitmap write) is conditional on token
  change / final iteration.
- Manual: in any batch function, ask when the replay guard is written vs
  when value moves. Guard-write deferred past payout = replayable within
  the call. Also check bitmap word/bit indices come from the claim being
  marked, not a neighbouring one.

## PoC sketch

```solidity
// Build claims[] with the attacker's own valid claim repeated N times
// for the same token, in one call.
distributor.claimRewards(claims);
assertGt(token.balanceOf(attacker), singleClaimAmount); // paid N times
```

## Fix

Mark claimed (set the bit) BEFORE transferring, on every iteration —
check-and-set per claim, not per token-run. Reject duplicate claims
within a batch.

## Audit checklist

1. Replay guard written before payout for EACH item?
2. Test repeating the same valid claim 2x in one call.
3. Bitmap indices derived from the current claim?
4. Same check for batch withdraw/unstake with per-item guards.

## References

- Damn Vulnerable DeFi, "The Rewarder" — canonical form of this pattern.
