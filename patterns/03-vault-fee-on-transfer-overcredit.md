# Escrow credited from requested amount, not amount received

Class: vault-accounting
Severity: High to Critical (pooled-fund drain)
Tags: fee-on-transfer, escrow, accounting, rebasing

## Root cause

The contract credits the depositor's internal balance with the `amount`
parameter of the transfer instead of measuring what actually arrived
(`balanceAfter - balanceBefore`). With a fee-on-transfer (or rebasing)
token, the ledger over-credits every deposit; early withdrawers drain
pooled funds belonging to later users.

## Detection

- Grep: `transferFrom(...); balances[msg.sender] += amount` with no
  balance-delta measurement in between.
- Manual: for every token-accepting function, ask whether the credited
  amount is the requested amount or the received amount. Check the token
  whitelist: is a fee-on-transfer token admissible, now or via governance?

## PoC sketch

```solidity
// Fee token takes 10% per transfer.
vault.deposit(100 ether);        // ledger credits 100, vault received 90
vault.withdraw(100 ether);       // pays 100 from the pool
// Repeat / pool now short 10 per cycle; last users cannot withdraw.
```

Assert ledger total exceeds actual token balance after deposits.

## Fix

Measure received amount: snapshot `balanceOf` before and after the
transfer, credit the delta. Or reject fee-on-transfer tokens explicitly
and enforce it in the listing path.

## Audit checklist

1. Every `transferFrom` + credit pair: requested or received amount?
2. Same check for `transfer` payouts with fee tokens (receiver shorted).
3. Rebasing tokens: does accounting assume balances only move via the
   contract's own functions?
4. Test with a mock fee-on-transfer token (1% and 10%).

## References

- Trail of Bits / OpenZeppelin guidance on fee-on-transfer token handling.
- Disclosed lending/vault reports on balance-delta accounting.
