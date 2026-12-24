# Bridge message expiry not enforced (stale message executed at a moved state)

Class: bridge
Severity: High
Tags: bridge, message, expiry, deadline, replay-window

## Root cause

Cross-chain messages carry an expiry or deadline on the source
chain, but the destination executor ignores it, checks it
against the wrong clock (source block number read as a
timestamp, or the reverse), or only checks it for some message
types. A message that was meant to be valid for minutes stays
executable for months, so anyone holding the signed payload
can execute it later when prices, allowlists, or contract
state have moved in their favour: a stale swap instruction, a
governance action approved under old conditions, a withdrawal
authorised before a freeze.

## Detection

- Does the message schema carry expiry/deadline, and does the
  destination verify it against `block.timestamp` on every
  execution path, including retries and batch execution?
- Are units consistent end to end (seconds vs milliseconds vs
  block numbers) on both chains?
- Fork test: craft or capture a message with a short expiry,
  warp the destination past it, execute, and compare with a
  fresh message. Also test the boundary value itself.

## PoC sketch

Unit test: message expires at T, executor runs it at T+1
month and the transfer or call succeeds. Show the message
fields, destination timestamp, and the state change that the
expiry was meant to prevent.

## Fix

Enforce expiry on the destination on every path, in one unit,
bound into the signed payload so it cannot be edited, and
treat expired messages as permanently dead rather than
retryable. Test execution either side of the boundary.

## Audit checklist

1. Expiry inside the signed payload, not just metadata?
2. Destination checks it on single, batch, and retry paths?
3. Units and clocks consistent across both chains?
4. Expired message cannot be revived by re-submission?
