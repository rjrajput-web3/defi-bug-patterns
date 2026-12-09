# Unbounded-loop gas griefing DoS (array growth bricks the function)

Class: denial-of-service
Severity: Medium to High (withdrawals/distributions permanently stuck)
Tags: dos, unbounded-loop, gas, array, griefing, pagination

## Root cause

A function loops over an array whose length users can grow —
depositors, stakers, voters, orders, recipients — with no cap and
no pagination. Each entry costs gas; once the array is large
enough, the loop exceeds the block gas limit and the function
reverts forever. If that function is the only withdrawal,
distribution, or settlement path, funds are locked permanently.
Attackers accelerate it cheaply: many dust deposits from fresh
addresses (or one address if duplicates are allowed) inflate the
array until honest calls no longer fit in a block. The bug is
often invisible in tests with three users and fatal at three
thousand.

## Detection

- Grep: `for (` loops over storage arrays (`users.length`,
  `stakers.length`, `orders.length`) in withdraw/distribute/
  settle/liquidate paths; is there a cap, a page size, or a
  pull-based alternative?
- Manual: who can append to the array, at what cost per entry?
  Can one address append repeatedly? Is removal O(n) shifting?
- Estimate gas per iteration and multiply by realistic user
  counts — if 1,000 entries already approach block limits, the
  design is broken before any attacker acts.
- Check admin rescue paths: can the owner page through or reset
  the array, or is the brick permanent?

## PoC sketch

```solidity
// 1. Register N dust stakers (loop in test setup).
// 2. Call distribute()/withdrawAll(); measure gas / expect
//    out-of-gas revert at realistic N.
// 3. Assert no alternative path lets an honest user exit.
// Control: paginated distribute(start, count) or pull-based
// claim() completes for every user at the same N.
```

## Fix

Prefer pull over push: let each user claim their own share in
O(1). Where batch processing is required, paginate with explicit
start/count parameters and a resumable cursor, cap array growth
per address (no duplicate entries), and use swap-and-pop removal
instead of shifting. Never make a user's exit depend on the
total number of other users.

## Audit checklist

1. Any loop over a user-growable array in a funds-moving path?
2. Pagination or pull-based claim available?
3. Duplicate entries from one address prevented?
4. Gas at 1,000 / 10,000 entries estimated and tested?
5. Removal O(1) (swap-and-pop), not array shifting?
6. Admin recovery path if the array is already oversized?

## References

- SWC-128 (DoS with block gas limit); pull-payment pattern in
  OpenZeppelin docs; audit findings where distributor loops
  bricked after array growth.
