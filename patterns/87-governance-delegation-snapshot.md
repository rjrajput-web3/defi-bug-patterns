# Governance delegation snapshot mismatch (delegated power counted at vote time, not proposal snapshot)

Class: governance
Severity: High
Tags: governance, delegation, snapshot, voting-power

## Root cause
Voting power is snapshotted for balances but delegation is
read live, or the reverse. An attacker delegates after the
proposal snapshot, votes, undelegates, and delegates the
same tokens to a second account to vote again; or borrows
tokens, delegates to themselves mid-vote, and returns them.
Checkpointed balances with uncheckpointed delegation (or a
delegation checkpoint written at vote time) double-counts
the same underlying tokens across accounts.

## Detection
- Are balances and delegation both checkpointed at the
  proposal snapshot block?
- Can delegation change after the snapshot affect power on
  an open proposal?
- Fork test: snapshot, then move or re-delegate tokens and
  vote from two accounts; sum the counted power.

## PoC sketch
Fork test: 100 tokens, proposal created. Attacker votes
with 100 via account A, re-delegates to account B, votes
again with 100. Counted power is 200 from 100 tokens, or a
flash-borrowed delegation swings a live vote.

## Fix
Checkpoint delegation at the same snapshot as balances
(past-votes style lookups for both), ignore post-snapshot
delegation changes for open proposals, and test re-delegation
between two voting accounts.

## Audit checklist

1. Delegation checkpointed at the proposal snapshot block?
2. Post-snapshot delegation changes cannot affect open proposals?
3. Same tokens cannot vote from two accounts via re-delegation?
4. Flash-borrowed tokens cannot gain delegated power mid-vote?
