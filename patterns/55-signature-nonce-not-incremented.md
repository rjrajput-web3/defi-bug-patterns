# Signature nonce not incremented (one signature, unlimited replay)

Class: signature
Severity: High to Critical
Tags: nonce, replay, eip712, permit, meta-transaction, claim

## Root cause

A signed action is verified against a nonce, but the nonce is never
incremented (or is incremented on a different path than the one that
pays out). The same signature stays valid forever, so anyone who sees
it once — in the mempool, an event log, or a previous claim — can
replay the payout, vote, or authorisation until the contract is empty
or the deadline passes.

## Detection

- Trace every signature-verification site: is the nonce read, checked,
  AND written back in the same transaction, before the external call?
- Check batch/multicall paths: does each item consume its own nonce, or
  does the batch verify once and execute many times?
- Look for nonce stored per-signer but checked per-something-else
  (per-token, per-order), letting one signature replay across buckets.
- Failed-call paths: if the payout call reverts after verification,
  is the nonce still consumed? If not, retry loops are free.

## PoC sketch

```solidity
// Sign one claim for amount A with nonce n.
// Execute claim(sig) -> balance +A.
// Execute claim(sig) again, unchanged -> balance +A again.
// Control: fixed contract reverts on the second call (nonce moved).
```

## Fix

Increment (or mark used) the nonce before any external call, in the
same function that verifies it, and bind the signature to chain id,
contract address, amount, recipient, and deadline. Add a replay test
that submits the identical signature twice and expects a revert.

## Audit checklist

1. Nonce written back on every success path, before external calls?
2. Batch paths consume one nonce per item?
3. Signature binds chain, contract, amount, recipient, deadline?
4. Double-submit replay test present?
