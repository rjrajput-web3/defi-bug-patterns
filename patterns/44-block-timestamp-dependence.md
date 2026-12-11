# Block.timestamp dependence (miner-manipulable time)

Class: time-and-randomness
Severity: Medium to High (deadline, randomness, and lockup bypass)
Tags: timestamp, block-timestamp, miner, validator, randomness, deadline

## Root cause

`block.timestamp` is set by the block producer, who can move it
within a small window (roughly 12 seconds on Ethereum, more on
some chains) with no penalty. Any logic that treats the timestamp
as exact — a deadline, a lockup expiry, a randomness seed, a
vesting cliff, a "first caller in this window wins" rule — is
decided partly by whoever builds the block. A validator can nudge
a deadline to include or exclude a transaction, pick a
favourable seed for a lottery or loot box, or unlock funds a few
seconds early. The window is small, so the impact is bounded —
but where a single second decides who wins a prize, who gets
liquidated, or whether a bid lands, the window is the whole
attack. The worse variant is using `block.timestamp` as a source
of randomness: it is fully known to the block producer before
the block is built, so the outcome is chosen, not random.

## Detection

- Grep: `block.timestamp` — every use. Sort into: (a) coarse
  checks with wide margins (lockups of days, vesting of months)
  — usually fine; (b) exact comparisons (`==`, tight windows,
  per-second logic) — suspicious; (c) randomness seeds, winner
  selection, lottery draws — the finding.
- Manual: for each use, ask "what changes if the producer moves
  this by 15 seconds?" If the answer is "who wins / who pays /
  whether this reverts", it is a real bug. Check randomness:
  `keccak256(block.timestamp, ...)` is predictable to the
  producer, and often to anyone watching the mempool.
- Check cross-chain: chains with longer block times or
  producer-controlled timestamps widen the window.

## PoC sketch

```solidity
// 1. Deploy a contract that picks a winner from
//    keccak256(block.timestamp, block.prevrandao) or enforces a
//    deadline with block.timestamp.
// 2. In a local test, warp the timestamp by +12s (vm.warp) and
//    show the winner / deadline outcome flips.
// 3. Show the same transaction succeeds or fails purely on the
//    chosen timestamp.
// Control: deadline uses a block-number-based window with a
// safety margin, and randomness comes from a VRF/commit-reveal
// source the producer cannot choose.
```

## Fix

Never use `block.timestamp` for randomness — use Chainlink VRF or
a commit-reveal scheme. For deadlines and lockups, use generous
margins (minutes, not seconds) so a 12-second nudge cannot flip
the outcome, and prefer block numbers for short windows. Where
exact timing matters, make the window explicit in the docs and
accept the producer's influence as a known risk.

## Audit checklist

1. Every `block.timestamp` use listed and classified?
2. Timestamp used as randomness anywhere?
3. Deadlines/lockups have margins wider than producer drift?
4. Exact `==` comparisons on timestamps?
5. Winner/prize selection producer-influenceable?
6. Cross-chain timestamp windows considered?

## References

- Ethereum consensus rules allow limited timestamp drift by the
  block producer; SWC-116 (block values as a proxy for time);
  recurring audit findings on timestamp-based randomness and
  tight deadlines.
