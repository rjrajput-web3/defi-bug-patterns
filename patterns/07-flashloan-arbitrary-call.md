# Flash loan with an arbitrary call (pool executes attacker calldata)

Class: flash-loan
Severity: Critical (full drain)
Tags: flash-loan, arbitrary-call, approve, callback

## Root cause

`flashLoan(amount, borrower, target, data)` transfers the loan, then runs
`target.call(data)` as the pool, and only checks the token balance
afterwards. Target and calldata are attacker-controlled. A 0-amount loan
with `target = token`, `data = approve(attacker, max)` makes the pool
approve the attacker for its whole balance — approve moves no tokens, so
the balance check passes. The attacker then `transferFrom`s everything.

## Detection

- Grep: low-level `call`/`functionCall`/`delegatecall` where target or
  calldata comes from user input, especially inside flash-loan/callback
  flows.
- Manual: for every such call ask what the callee can do *as the calling
  contract* — approve, transfer, set roles. A balance-only post-check
  covers token movement, not approvals or state changes.

## PoC sketch

```solidity
bytes memory approveCall =
    abi.encodeWithSignature("approve(address,uint256)", attacker, type(uint256).max);
pool.flashLoan(0, attacker, address(token), approveCall);
assertEq(token.allowance(address(pool), attacker), type(uint256).max);
token.transferFrom(address(pool), attacker, token.balanceOf(address(pool)));
assertEq(token.balanceOf(address(pool)), 0);
```

## Fix

Restrict the callback to a fixed interface on a known receiver
(`onFlashLoan`), whitelist targets (never the token itself), or require
`target == borrower`. Never pass raw user-supplied target + data to a
low-level call from a contract holding funds or approvals.

## Audit checklist

1. Find every user-controlled call target/calldata pair.
2. Test the approve trick with a 0-amount loan.
3. Check other pool privileges reachable via the call (roles, sweeps).
4. Treat any "callback with arbitrary target" as critical until the
   target is whitelisted.

## References

- Damn Vulnerable DeFi, "Truster" — canonical form of this pattern.
- ERC-3156 flash-loan standard (fixed callback interface).
