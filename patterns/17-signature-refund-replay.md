# Refund/cancel path doesn't invalidate the spent credential

Class: signature
Severity: High (replay against pooled funds)
Tags: signature, replay, refund, nonce, payment-ref

## Root cause

A payment reference / nonce / signature guards settlement
(`_chargeSettled[ref]`), but the refund or cancel path returns funds
without marking the credential consumed. The authorisation is already
public (it appeared in the failed call's calldata), so after refund
anyone can replay it and settle the refunded purchase with another
user's pooled funds. The second user's own settlement then fails.

## Detection

- Grep: replay-guard mappings (`settled`, `used`, `consumed`) and every
  function that ends a credential's lifecycle: settle, refund, cancel,
  expire, admin recovery.
- Manual: trace each guard key through ALL terminal states. A terminal
  path that returns value without consuming the key leaves a live,
  public, replayable authorisation.

## PoC sketch

```solidity
// Buyer A charge reverts after delivery; admin refunds via recover(refA)
// without marking refA settled. Product reactivates.
// Attacker calls settle(refA) — paid from buyer B's pooled balance.
// Assert: A settled twice (refund + settlement), B's settle reverts.
```

## Fix

Invalidate the credential on every terminal path: refund sets
`_chargeSettled[ref] = true` before transferring. Add deadlines to
attestations so stale authorisations die on their own.

## Audit checklist

1. For every replay-guard key, list all lifecycle-ending functions.
2. Verify each one marks the key consumed BEFORE moving value.
3. Are authorisations visible on-chain after failed/refunded attempts?
4. Test the sequence refund-then-replay with a second user's funds.

## References

- Disclosed payment-router reports on refund-without-invalidation.
