# Signed intent / keeper order expiry not enforced (stale order executed at a moved price)

Class: lending
Severity: Medium to High
Tags: intent, keeper, liquidation, deadline

## Root cause

A signed intent, limit order, or keeper liquidation order
carries an expiry or valid-until block, but the executor
checks the signature and the price condition without checking
the expiry, or checks it against a caller-supplied timestamp.
An order the user signed for one market state stays executable
in another: a liquidation intent fires after the position
recovered, a limit intent fills long after its thesis died.
Distinct from swap slippage/deadline (pattern 36): here the
order is asynchronous and third-party executed, so the user
cannot cancel by simply not sending the transaction.

## Detection

- Grep intent/order structs for expiry fields; trace every
  execute path: is expiry compared to block.timestamp or
  block.number on-chain, on every path?
- Is there a cancel path, and does execution check the
  cancelled set, or only the signature?
- Fork test: sign an intent, warp past expiry, move the
  price, execute as a keeper. Does it fill?

## PoC sketch

Unit/fork test: create intent with short expiry, warp past
it, shift oracle/pool price so execution is profitable to the
keeper and harmful to the signer, execute, and show the fill
succeeding on an expired order.

## Fix

Require block.timestamp <= expiry (and not cancelled) in the
executor for every order type, with the check inside the same
function that moves funds. Emit expiry in events so keepers
and UIs agree on validity.

## Audit checklist

1. Every asynchronous order type checks expiry on-chain?
2. Cancel state checked at execution, not just at signing?
3. Expiry compared to chain time, never caller input?
4. Expired-order execution test present and failing closed?
