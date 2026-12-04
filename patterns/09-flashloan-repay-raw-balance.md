# Flash-loan repayment checked on raw balance only (deposit-back)

Class: flash-loan
Severity: Critical (pool drain)
Tags: flash-loan, repayment, accounting, reentrancy

## Root cause

`flashLoan()` sends funds to the borrower's callback and only reverts if
`address(this).balance` (or token balance) dropped. The same pool exposes
`deposit()`/`withdraw()` on an internal ledger. The callback deposits the
borrowed funds back: raw balance is restored so the check passes, but the
loan is now a withdrawable credit. A later `withdraw()` drains the pool.
Raw balance and internal accounting are two different ledgers; the
callback moves value between them.

## Detection

- Grep: post-callback checks reading `address(this).balance` /
  `token.balanceOf(address(this))` instead of internal accounting.
- Manual: list every state-changing function the callback can reach
  (deposit, stake, approve, vote). Ask whether calling it with borrowed
  funds creates a claim or privilege.

## PoC sketch

```solidity
function execute() external payable {       // borrower callback
    pool.deposit{value: msg.value}();       // loan becomes a credit
}
// after flashLoan returns:
pool.withdraw();                            // drain
assertEq(address(pool).balance, 0);
```

## Fix

Track loans explicitly: snapshot internal accounting and require it
unchanged (or require repayment via a dedicated path, not `deposit()`),
or lock `deposit()` during the flash-loan callback (reentrancy lock
spanning the whole loan).

## Audit checklist

1. What does the post-callback invariant actually measure?
2. Can the callback satisfy the measured ledger while breaking the other?
3. Test deposit-back, stake-back, and vote-with-loaned-funds variants.
4. Check governance: flash-loaned voting power with no snapshot/holding
   period is the same family.

## References

- Damn Vulnerable DeFi, "Side Entrance" — canonical form of this pattern.
