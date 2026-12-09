# ERC-20 approve race condition (allowance change front-run)

Class: token-standards
Severity: Medium to High (spender extracts old + new allowance)
Tags: erc20, approve, allowance, frontrunning, race-condition

## Root cause

`approve(spender, N)` sets an absolute allowance. If an owner who
already approved `N` later approves `M` (intending to replace the
allowance), a watching spender can front-run the second approval:
spend `N` first, let the `M` approval land, then spend `M` too —
extracting `N + M` when the owner meant at most `M`. The race is
inherent to the ERC-20 interface, so the bug lives in protocols
and UIs that change a non-zero allowance to another non-zero value
without a zero-reset, and in contracts that call `approve` with a
fresh amount on a spender that may already hold an allowance
(routers, vaults approving strategies, migration contracts).
Impact needs a malicious or compromised spender, which is exactly
the party allowances are meant to constrain.

## Detection

- Grep: `.approve(` calls where the current allowance is not
  first reset to 0, and `safeApprove` (OpenZeppelin's version
  reverts on non-zero to non-zero changes for this reason).
- Manual: does the flow ever approve the same spender twice with
  different amounts (re-deposit, strategy rotation, fee change)?
  Does the UI warn or zero-reset when changing an allowance?
- Check `increaseAllowance`/`decreaseAllowance` availability —
  delta-based changes remove the race.
- Permit flows: a signed permit that sets an absolute allowance
  has the same front-run window before it lands.

## PoC sketch

```solidity
// 1. Owner approves spender 100 (tx A, landed).
// 2. Owner broadcasts approve(spender, 50) intending to reduce.
// 3. Spender front-runs: transferFrom(owner, spender, 100).
// 4. Approval of 50 lands; spender transferFrom(..., 50).
// Assert spender received 150, owner intended max 50 outstanding.
// Control: approve(0) then approve(50) caps extraction at 100
// already-spendable or 50, never 150.
```

## Fix

Never change a non-zero allowance directly to another non-zero
value: approve 0 first, wait for confirmation, then approve the
new amount — or use `increaseAllowance`/`decreaseAllowance`
where the token supports them. Prefer exact-amount approvals
that are fully consumed in the same transaction, and use
SafeERC20 `forceApprove` semantics deliberately, knowing the
zero-reset it performs. UIs should surface the race when a user
edits an existing allowance.

## Audit checklist

1. Any approve() that can run while allowance is already non-zero?
2. Zero-reset or delta-based allowance changes used?
3. Routers/vaults re-approving strategies on rotation?
4. Permit-based allowance changes front-runnable the same way?
5. Exact-amount, single-transaction approvals preferred?
6. UI warns on allowance edits?

## References

- ERC-20 approve race discussion (the well-known allowance
  front-running issue); OpenZeppelin SafeERC20 `safeApprove` /
  `forceApprove` rationale.
