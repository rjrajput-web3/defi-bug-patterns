# Vault donation breaks a strict share/balance invariant

Class: vault-accounting
Severity: High (permanent DoS) to Critical
Tags: erc4626, donation, balanceOf, invariant, dos

## Root cause

The vault guards a function with a strict equality between a share-derived
value and the raw token balance (e.g. `convertToShares(totalSupply) ==
totalAssets()` where `totalAssets()` is `asset.balanceOf(vault)`). A direct
ERC-20 transfer to the vault bypasses `deposit`, raises the balance without
minting shares, and breaks the equality forever. Even 1 wei is enough.

## Detection

- Grep: `balanceOf(address(this))` inside `totalAssets`, pricing, or guard
  functions; equality asserts between share math and raw balances.
- Manual: list every place that reads `asset.balanceOf` directly. Ask:
  can the balance change without shares changing (donation, force-feed via
  `selfdestruct`, fee-on-transfer rebasing)?

## PoC sketch

```solidity
vault.deposit(10_000 ether, user);
vault.flashLoan(100 ether, borrower);      // works
asset.transfer(address(vault), 1);         // 1-wei donation
vm.expectRevert();
vault.flashLoan(100 ether, borrower);      // bricked forever
```

Assert the guarded function reverts after donation and keeps reverting
after further deposits.

## Fix

Track deposited assets in storage instead of reading `balanceOf`, or allow
a tolerance in the invariant. Never assert exact equality between a
share-derived value and a raw balance.

## Audit checklist

1. List every direct `balanceOf` read in vault accounting.
2. Test every invariant with a 1-wei direct transfer.
3. Check force-feed paths: `selfdestruct`, coinbase payments, airdrops.
4. Confirm the DoS is permanent (no admin reset path) before claiming it.

## References

- Damn Vulnerable DeFi, "Unstoppable" — canonical form of this pattern.
- OpenZeppelin ERC-4626 docs on donation and share-price manipulation.
