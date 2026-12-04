# First-deposit inflation and virtual-offset inversion

Class: vault-accounting
Severity: High to Critical (fund theft)
Tags: erc4626, inflation, virtual-offset, first-deposit, slash

## Root cause

Two forms. (a) Classic: the first depositor deposits 1 wei for 1 share,
then donates a large amount directly to the vault. Share price explodes;
the next depositor's shares round to zero and their deposit is captured.
(b) Inversion: a virtual-offset defense assumes `totalSupply == 0` whenever
`totalAssets == 0`. A slash/payout that reduces assets without burning
shares reaches `totalAssets == 0 && totalSupply > 0`; then a 1-wei deposit
mints `supply + 1` shares — a majority of supply — and captures most future
yield.

## Detection

- Grep: `convertToShares`, `_decimalsOffset`, `totalSupply + 10**`,
  slash/payout/loss functions that change assets without touching supply.
- Manual: verify the invariant behind the defense, not just its presence.
  Trace every function that changes assets or supply independently.

## PoC sketch

```solidity
// Classic form
attacker.deposit(1);                        // 1 share
asset.transfer(vault, 100_000 ether);       // inflate price
uint256 shares = victim.deposit(50_000 ether);
assertEq(shares, 0);                        // victim captured

// Inversion form: after full slash (assets 0, supply S > 0)
uint256 s = attacker.deposit(1);
assertGt(s, vault.totalSupply() / 2);       // majority from 1 wei
```

## Fix

Virtual offset with a sufficiently large offset, dead shares on first
deposit, or minimum first deposit. For the inversion form: when
`totalAssets == 0 && totalSupply > 0`, revert deposits (require re-seed),
mint 1:1, or burn surviving shares during the slash.

## Audit checklist

1. Compute `deposit(1 wei)` shares in every reachable vault state,
   including post-loss and post-slash states.
2. Test the empty-vault and zero-assets-with-supply states explicitly.
3. Check `deposit`/`mint` revert on zero shares (covers only one rounding
   direction — verify both).
4. Confirm donations cannot move share price (internal accounting).

## References

- OpenZeppelin ERC-4626 inflation-attack analysis and virtual-offset docs.
- Immunefi disclosed reports on post-slash virtual-offset inversion.
