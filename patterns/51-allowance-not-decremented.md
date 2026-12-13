# Allowance not decremented on transferFrom (one approval, infinite spend)

Class: token-standards
Severity: Critical (approved spender drains beyond the approved amount)
Tags: erc20, allowance, transferFrom, approve, infinite-spend

## Root cause

`transferFrom` must reduce `allowance[owner][spender]` by the amount
spent (except the conventional `type(uint256).max` infinite approval).
Custom token code that checks the allowance but forgets to decrement
it, decrements the wrong pair (spender/owner swapped), or decrements
after an external call that can re-enter, turns a one-time approval
of 100 into unlimited spending of the owner's whole balance.

## Detection

- Read `transferFrom` line by line: check, decrement, transfer, in
  that order, with the same owner/spender pair throughout.
- Grep allowance writes: any path (permit, batch transfer, router
  helper) that spends without the decrement?
- Check the infinite-approval shortcut does not also skip the
  balance check or apply to finite approvals.
- Look for decrement inside unchecked blocks that can underflow
  when amount > allowance on a second call.

## PoC sketch

```solidity
// Owner approves spender for 100. Spender calls transferFrom(100)
// three times. Assert total received == 300 > approved 100.
// Control: fixed token reverts on the second call.
```

## Fix

Decrement allowance before moving funds (checks-effects-interactions),
skip decrement only for exact `type(uint256).max`, and unit-test
repeated spends against a finite approval.

## Audit checklist

1. Allowance decremented on every spend path, correct pair?
2. Decrement before any external call / token hook?
3. Infinite-approval shortcut scoped to max value only?
4. Repeated-spend test against finite approval present?
