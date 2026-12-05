# Governance voting power read at execution time (flash-loan voting)

Class: governance
Severity: Critical (treasury drain via passed malicious proposal)
Tags: governance, flash-loan, voting, snapshot, quorum

## Root cause

Voting weight is the caller's current token balance at vote time, with
no snapshot of voting power at proposal creation. An attacker
flash-borrows a majority of the governance token, votes (and, where
timelock is short or absent, executes), then repays — all in one
transaction. Variants: quorum computed from live totalSupply that the
attacker inflates by minting/borrowing, or delegation checkpoints that
can be moved after the proposal is created.

## Detection

- Grep: `balanceOf` / `getVotes` inside `castVote` without a snapshot
  block parameter; `proposalSnapshot` missing; quorum reading live
  `totalSupply`.
- Manual: when is voting power measured — proposal creation, vote
  start, or vote cast? Can tokens acquired after the proposal exists
  still vote on it? Is there a timelock between queue and execute, and
  does it exceed one block?

## PoC sketch

```solidity
// Flash-borrow > quorum of gov token, castVote(proposalId, For),
// queue + execute (if timelock allows), repay. Assert proposal passed
// and treasury moved, attacker net balance unchanged after repay.
```

Fork test against the real governor + token; control case: same vote
without the flash loan fails quorum.

## Fix

Snapshot voting power at proposal creation (ERC20Votes checkpoints,
`getPastVotes(account, snapshotBlock)`), quorum from snapshot supply,
and a timelock long enough for the community to react.

## Audit checklist

1. Voting power source: snapshot block or live balance?
2. Can post-proposal token acquisition vote on that proposal?
3. Quorum denominator: snapshot supply or live supply?
4. Timelock delay between queue and execute (blocks vs seconds)?
5. Flash-loan liquidity for the gov token on any venue?

## References

- Disclosed governance takeovers via flash-borrowed voting power
  (e.g. Beanstalk, 2022) and audit findings on missing snapshots.
