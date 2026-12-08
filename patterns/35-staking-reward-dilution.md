# Staking reward dilution via late joiner (reward-per-share computed before deposit)

Class: staking
Severity: Medium to High (reward theft from existing stakers, pool drain over time)
Tags: staking, rewards, dilution, reward-per-share, deposit-ordering

## Root cause

The contract updates the global `rewardPerToken` (or accrues
pending rewards) using the total staked supply BEFORE crediting a
new deposit, or it credits a new staker with rewards that accrued
while they held nothing. Two shapes: (a) `stake()` adds the new
amount to `totalSupply` first, then calls the reward-update that
divides accrued rewards by the now-larger supply, so the newcomer
immediately owns a slice of rewards earned before they joined —
existing stakers are diluted; (b) `stake()` pays out or records
`rewardDebt` from a stale per-share value, so the newcomer is
credited for the whole period since the last update instead of
from their join time. Either way the invariant "you only earn for
the time and amount you actually staked" is broken, and an
attacker can join right before a large reward distribution,
collect a share, and exit.

## Detection

- Grep: in `stake()` / `deposit()`, the order of `totalSupply +=
  amount`, the reward-accrual update, and the user's
  `rewardDebt` / `userRewardPerTokenPaid` write. Accrual must use
  the pre-deposit supply; the user's paid-marker must be set to
  the current per-share value at join time.
- Manual: simulate a deposit immediately before a reward is added
  — does the newcomer receive any of it? Simulate a deposit,
  wait, withdraw, re-deposit — does the second deposit re-earn
  the same window?
- Check: is `rewardDebt` set from the live `rewardPerToken` at
  stake time, or from a cached/stale value? Does `getReward`
  compute from `userRewardPerTokenPaid` at all?

## PoC sketch

```solidity
// 1. Alice stakes 100 for a full reward period; rewards accrue.
// 2. Attacker stakes 100 one block before the period ends.
// 3. Attacker claims: assert the attacker receives ~0 (they
//    staked for ~0 time), not ~50% of the period's rewards.
// 4. Assert Alice still receives her full share.
```

Control: with the fix (accrue with pre-deposit supply, set the
newcomer's paid-marker to the current per-share value) the
attacker's claim for that period is ~0 and Alice's is unchanged.

## Fix

Always accrue rewards and update `rewardPerToken` using the
pre-deposit total supply, then credit the deposit, then set the
new staker's `rewardDebt` (or `userRewardPerTokenPaid`) to the
current per-share value so they earn only from join time onward.
Mirror the ordering on withdraw (accrue first, then reduce
supply). Fuzz the invariant: a user's earned rewards must equal
their time-weighted share, and a zero-time staker earns zero.

## Audit checklist

1. In stake(), does accrual run before or after totalSupply
   changes?
2. Is the newcomer's rewardDebt set to the current per-share
   value at join time?
3. Can a deposit immediately before a distribution capture
   pre-join rewards?
4. Does withdraw mirror the same ordering?
5. Is there a first-deposit edge case (zero supply) that divides
   by zero or credits the full accrual?
6. Time-weighted invariant fuzzed (zero-time staker earns zero)?

## References

- Synthetix-style staking rewards (`rewardPerToken`,
  `userRewardPerTokenPaid`); reward-dilution findings in staking
  audit reports where deposit ordering let late joiners capture
  accrued rewards.
