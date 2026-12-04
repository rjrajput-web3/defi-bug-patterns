# Reward-per-token truncation starves stakers

Class: rounding-precision
Severity: Medium to High (rewards lost / misallocated)
Tags: staking, reward-per-token, truncation, accumulator

## Root cause

The staking accumulator updates with plain integer division:
`rewardPerToken += elapsed * rate / totalStaked`. When
`elapsed * rate < totalStaked` the increment truncates to zero — and
`lastUpdate` still advances, so that interval's emission is lost forever.
Frequent updates (any stake/unstake/claim triggers one) can starve
everyone; small stakers round to zero even when the accumulator moves.
Emission silently vanishes or concentrates in whoever updates least.

## Detection

- Grep: `rewardPerToken`, `accRewardPerShare`, accumulator updates
  without a precision multiplier (1e18/1e36 scaling).
- Manual: compute the increment at realistic rate/totalStaked/update
  frequency. If a per-block or per-day increment can be 0, the pattern
  is live. Check whether `lastUpdate` advances on zero increments.

## PoC sketch

```solidity
staking.stake(1_000_000 ether);   // whale
staking.stake(1 ether);           // dust staker (separate account)
vm.warp(block.timestamp + 30 days);
assertEq(staking.earned(dust), 0); // starved by truncation
```

Compare against expected pro-rata emission (rate × time × share).

## Fix

Scale the accumulator (`elapsed * rate * 1e18 / totalStaked`, earned
divides back). Use a precision factor large enough that increments
survive at maximum expected totalStaked. Alternatively accrue rewards in
a separate undistributed pool instead of dropping truncated remainders.

## Audit checklist

1. Accumulator precision factor present and large enough?
2. Zero-increment updates: is emission lost or carried forward?
3. Dust staker earned over long horizons vs pro-rata expectation.
4. Update-frequency griefing: can frequent small stakes reset accrual?

## References

- Synthetix StakingRewards accumulator design (scaled reward-per-token).
