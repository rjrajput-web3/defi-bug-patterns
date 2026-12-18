# Staking reward index not settled on transfer (rewards follow the wrong holder)

Class: staking
Severity: Medium to High
Tags: staking

## Root cause

Rewards accrue via a global reward-per-token index and a per-user checkpoint. If the staking token is transferable (or positions are NFTs that change hands) and transfer does not settle both sides' checkpoints, the buyer inherits rewards accrued before they held anything, and the seller keeps a checkpoint that can claim again or blocks their next deposit. Variants: unstake-and-restake resetting the checkpoint to harvest twice, and reward debt not updated on partial withdrawal.

## Detection

- Is the staking receipt transferable? Does the transfer hook update reward checkpoints for sender and receiver?
- Partial withdraw: is rewardDebt/checkpoint scaled, or left at the pre-withdrawal value?
- Claim, transfer, claim again from the other side: who gets paid?
- NFT positions: does transfer move the accrued-rewards field, reset it, or leave it with the old owner?

## PoC sketch

Fork test: stake, accrue rewards, transfer the receipt to a fresh address, claim from the buyer and show rewards paid for a period they never staked; or double-claim across seller and buyer. Amounts in numbers.

## Fix

Settle rewards on every balance-changing event: transfer, partial withdraw, restake. Update both checkpoints in the transfer hook, or make the receipt non-transferable and say so. Keep claimable rewards attached to whoever bore the staking period.

## Audit checklist

1. Invariant stated and checked after every state change?
2. Cached values cannot drift from live balances/indexes?
3. Transfer and partial-exit paths settle accounting?
4. Fork test shows the excess/shortfall in numbers?
