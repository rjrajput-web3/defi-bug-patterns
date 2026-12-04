# Fixed flash-loan fee charged to the receiver, not the caller

Class: flash-loan
Severity: High (griefing drain of any approver)
Tags: flash-loan, fee, griefing, receiver

## Root cause

The pool transfers the loan to a receiver and pulls `amount + FIXED_FEE`
from the receiver via `transferFrom`. The caller chooses the receiver.
Anyone can name a victim contract (that has approved the pool) as
borrower: ten zero-amount loans at a 1-token fixed fee drain the victim's
whole balance while the attacker spends nothing.

## Detection

- Grep: `transferFrom(receiver, ..., amount + fee)` in flash-loan code;
  fee payer != `msg.sender`.
- Manual: trace exactly whose balance pays each fee and who picks the
  counterparty. Check zero-amount loans: do they still charge full fee?

## PoC sketch

```solidity
for (uint256 i = 0; i < 10; i++) {
    pool.flashLoan(0, victim, harmlessTarget, harmlessData);
}
assertEq(token.balanceOf(victim), 0);   // drained by fees
assertEq(token.balanceOf(attacker), 0); // attacker spent nothing
```

Precondition: victim has approved the pool (common for borrower contracts).

## Fix

Charge the fee to the caller, or require the receiver to opt in (be the
caller / implement a consent callback). Make the fee proportional so a
zero-amount loan costs zero.

## Audit checklist

1. In any callback pattern, trace who pays and who chooses.
2. Test a zero-amount loan naming a third-party receiver.
3. Check fixed fees against zero/1-wei amounts.
4. Look for the same misattribution in liquidation/keeper fees.

## References

- Damn Vulnerable DeFi, "Naive Receiver" — canonical form of this pattern.
