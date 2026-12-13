# Flash-loan callback reentrancy (state read mid-loan)

Class: flash-loan
Severity: High to Critical (borrowed balance treated as real collateral/deposit)
Tags: flash-loan, callback, reentrancy, executeOperation, onFlashLoan, mid-loan-state

## Root cause

A flash loan hands control to the borrower inside a callback while the
borrowed funds sit in the borrower's (or pool's) balance. Any function
callable during that window that reads balance, shares, collateral, or
price as if it were settled state can be fooled: deposit the borrowed
funds, mint shares or borrow against them, withdraw, then repay the
loan with the same money. The repayment check passes; the protocol
kept the inflated claim.

## Detection

- List every external/public function reachable during the callback:
  deposit, mint, borrow, redeem, liquidate, vote, claim.
- Check for a reentrancy guard shared between the flash-loan entry
  point and those functions (separate guards = no protection).
- Trace balance-based accounting: shares or health computed from
  `balanceOf(address(this))` while a loan is outstanding.
- Look for callback authentication gaps: anyone can call the callback
  directly, or the initiator check is missing.

## PoC sketch

```solidity
// 1. Flash-borrow X. 2. In callback: deposit X, mint shares / borrow Y.
// 3. Withdraw or keep claim. 4. Repay X + fee. Assert net profit > 0.
// Control: shared guard or settled-state accounting makes step 2 revert.
```

## Fix

One reentrancy lock across flash loan and all state-changing entry
points, accounting from internal settled balances (never raw balance
mid-loan), and strict callback caller + initiator authentication.

## Audit checklist

1. Shared guard between flash loan and deposit/borrow/redeem?
2. Any raw-balance accounting readable during the callback?
3. Callback authenticates caller and initiator?
4. PoC asserts profit after full repayment, not just mid-loan state?
