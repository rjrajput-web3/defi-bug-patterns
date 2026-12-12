# Permit deadline not enforced (expired signature still valid)

Class: signature
Severity: Medium to High (stale approvals usable indefinitely)
Tags: permit, eip-2612, deadline, signature, expiry

## Root cause

EIP-2612 `permit` takes a `deadline` the signer agreed to, but a hand-rolled implementation that never checks `block.timestamp <= deadline` (or checks the wrong field) makes every permit signature valid forever. A signature the user meant for one session, leaked in a mempool, a log, or an old frontend bundle, can be replayed months later to set an allowance and drain whatever balance exists then. Nonce consumption stops exact replay, not first use of a stale signature.

## Detection

- Grep permit implementations for `deadline`: is it compared to `block.timestamp` before the allowance is set, on every path?
- Check custom permit variants (permit2-style, gasless approvals) for the same missing expiry check.
- Confirm the signed struct actually includes the deadline that is checked (signed-but-unchecked is the hit).

## PoC sketch

```solidity
// Sign a permit with deadline = now (or past).
// Warp time forward 30 days; submit permit; assert allowance set.
// Control: a correct implementation reverts PermitExpired.
```

## Fix

Check `if (block.timestamp > deadline) revert PermitExpired();` before signature recovery/allowance, and sign the same deadline value that is enforced. Prefer audited EIP-2612 implementations.

## Audit checklist

1. Deadline compared to block.timestamp on every permit path?
2. Signed deadline == enforced deadline?
3. Expired-signature test present?
4. Custom gasless-approval variants checked too?
