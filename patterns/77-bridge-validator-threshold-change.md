# Bridge validator threshold change without in-flight message protection

Class: bridge
Severity: High to Critical
Tags: bridge, validators, threshold

## Root cause

Governance or an admin can lower the validator threshold (or
rotate the validator set) with immediate effect, and messages
signed under the old set/threshold are verified against the
new one. A lowered threshold retroactively makes old,
partially-signed messages executable, or a rotated set lets
a small new quorum finalise withdrawals that were never
approved by the original quorum. The change itself may be
legitimate; applying it to in-flight messages is the bug.

## Detection

- Is there a timelock or activation delay on threshold/set
  changes, and an epoch or set-version bound into each
  message digest?
- Are pending messages re-verified against the set that was
  active when they were signed, or the current set?
- Fork test: collect signatures below the old threshold,
  lower the threshold, execute the old message.

## PoC sketch

Unit test: 3-of-5 bridge, message signed by 2 validators
cannot execute. Admin lowers threshold to 2 (or rotates to a
2-validator set); the same message now executes and releases
funds. Show execution before/after with identical signatures.

## Fix

Bind validator-set epoch into the message digest and verify
against the epoch's set and threshold. Timelock threshold
changes and expire or explicitly migrate in-flight messages;
never let a configuration change upgrade old signatures.

## Audit checklist

1. Set epoch/version inside the signed digest?
2. Threshold changes timelocked with an activation delay?
3. In-flight messages expire or migrate explicitly?
4. Rotation cannot reduce approval for already-signed messages?
