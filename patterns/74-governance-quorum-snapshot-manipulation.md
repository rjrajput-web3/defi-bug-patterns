# Governance quorum read from live supply (quorum shrinks or grows after voting opens)

Class: governance
Severity: High to Critical
Tags: governance, quorum, snapshot

## Root cause

Quorum is computed from total supply or total delegated power
at execution or counting time instead of the proposal's
snapshot block. Supply is not static: burns, mints, staking
unlocks, or a large holder undelegating between proposal
creation and execution change the denominator, so a proposal
that never reached quorum at its snapshot passes, or one that
did reach it fails. An attacker who can move supply cheaply
(flash-mintable governance token, bridge mint, reward mint)
can shrink the denominator for exactly one count.

## Detection

- Find quorum(): does it take a block number / timepoint, and
  is the proposal's snapshot passed, or current block?
- Trace supply-changing functions callable during an active
  proposal: mint, burn, stake, unstake, delegate, bridge.
- Test: create proposal, vote below quorum, burn/undelegate
  to shrink live supply, execute. Does it pass?

## PoC sketch

Fork/unit test with a governor mock: proposal with votes
below snapshot quorum, then a supply reduction before
execution, showing execute() succeeding where the snapshot
math says it must fail (and the mirror: quorum inflation
blocking a passed proposal).

## Fix

Compute quorum from the proposal snapshot (past total supply /
past votes at snapshot block) and store it at creation.
Snapshot every governance denominator the same way votes
themselves are snapshotted.

## Audit checklist

1. Quorum denominator snapshotted at proposal creation?
2. Supply/delegation changes during voting cannot move it?
3. Execute path uses stored quorum, not a live recompute?
4. Test covers both shrink-to-pass and inflate-to-block?
