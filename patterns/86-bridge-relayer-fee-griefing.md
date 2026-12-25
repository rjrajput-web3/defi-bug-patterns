# Bridge relayer fee griefing (relayer fee claimed without delivery, or delivery blocked to extract fees)

Class: bridge
Severity: Medium to High
Tags: bridge, relayer, fee, griefing, message

## Root cause
The relayer fee is paid on a step that does not prove
delivery: claiming the fee on message submission, on a
partial or failed execution, or repeatedly for the same
message. The mirror form: one relayer can lock or front-run
delivery so honest relayers cannot execute, then charge the
user again, or let the message expire and collect a
cancellation or retry fee. Small per message, it scales to
draining the fee pool or taxing every transfer.

## Detection
- When exactly is the relayer fee released: submission,
  execution attempt, or verified successful delivery?
- Can the same message pay the fee twice, or pay on a
  reverting execution?
- Can a relayer block others (exclusive lock, front-run
  with a failing call) and still collect?
- Fork test: relay a message that fails on destination and
  measure fees paid versus state delivered.

## PoC sketch
Fork test: bridge 100 with a 1 unit relayer fee. Attacker
relays with parameters that make destination execution
revert, collects the fee, repeats on retry. User funds stay
locked or arrive late while fees drain per attempt.

## Fix
Release the fee only on verified successful execution,
bind one fee payment per message id, make failed attempts
unpaid or bonded, and keep delivery permissionless with no
exclusive relayer lock.

## Audit checklist

1. Fee released only after successful destination execution?
2. One fee per message id, enforced on-chain?
3. Failed or reverting relay attempts earn nothing?
4. No relayer can lock delivery against others?
