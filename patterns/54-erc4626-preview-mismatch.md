# ERC-4626 preview vs actual mismatch (previewDeposit lies)

Class: vault-accounting
Severity: Medium to High
Tags: erc4626, preview, deposit, mint, rounding, fees

## Root cause

ERC-4626 requires previewDeposit/previewMint/previewWithdraw/previewRedeem to match what the state-changing call actually does in the same state (rounding in the vault's favour, fees included). Vaults that compute previews without fees, with different rounding, or from a different totalAssets snapshot make integrators and routers misprice deposits and withdrawals; an attacker who can move the snapshot between preview and execution extracts the difference.

## Detection

- Diff preview math against deposit/mint/withdraw/redeem math line by line: fees, rounding direction, snapshot source.
- Fuzz: in one state, assert preview == actual for random amounts and fee settings.
- Check maxDeposit/maxWithdraw consistency with previews too.
- Look for fee-on-transfer or donation-sensitive totalAssets feeding one path but not the other.

## PoC sketch

```solidity
// Fuzz amount a: p = vault.previewDeposit(a);
// shares = vault.deposit(a, attacker);
// assert shares == p; repeat for mint/withdraw/redeem.
// Control: fixed vault matches on all four.
```

## Fix

Share one internal conversion function between preview and execution paths, include fees in previews, and round in the vault's favour per the standard. Fuzz preview-vs-actual in CI.

## Audit checklist

1. Preview and execution share conversion math?
2. Fees included in previews?
3. Rounding direction per ERC-4626?
4. Preview-vs-actual fuzz test present?
