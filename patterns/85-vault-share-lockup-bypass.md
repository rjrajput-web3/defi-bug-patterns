# Vault share lockup bypass (locked shares moved or redeemed early via a second path)

Class: vault-accounting
Severity: High
Tags: vault, lockup, vesting, shares, transfer

## Root cause
Shares are locked until a timestamp or epoch, but the lock is
enforced on only one path. Variants: `redeem` checks the lock
while `withdraw` does not; transfer is blocked but approval
plus `transferFrom` moves locked shares to a fresh address
with no lock record; wrapping, migrating, or staking the
shares converts them into an unlocked receipt; the lock is
keyed to the depositor while shares are freely transferable,
so the lock never follows the shares. Early exit also breaks
any reward or penalty maths priced on the lock.

## Detection
- List every exit and movement path: redeem, withdraw,
  transfer, transferFrom, wrap, migrate, stake, burn.
- Which paths check the lock, and is the lock keyed to the
  holder, the shares, or the original depositor?
- Fork test: deposit into a lock, then try each second path
  before expiry and measure assets received.

## PoC sketch
Fork test: deposit 1,000 into a 30-day lock. Direct redeem
reverts. Via the unchecked path (transfer to fresh address,
then redeem, or wrap then unwrap) the attacker holds the
underlying assets on day 1, plus any lock-priced rewards.

## Fix
Enforce the lock in one internal hook every movement and
exit path passes through, key lock state to the shares
themselves so it travels on transfer, and test every exit
path against an active lock before launch.

## Audit checklist

1. Lock checked on redeem, withdraw, transfer, and wrap paths?
2. Lock state follows the shares, not just the depositor?
3. Receipt or wrapped forms inherit the remaining lock?
4. Rewards priced on lock duration cannot be kept after early exit?
