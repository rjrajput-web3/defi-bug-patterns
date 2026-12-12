# Missing access control on mint/burn (anyone prints or destroys supply)

Class: access-control
Severity: Critical (unbounded mint / forced burn)
Tags: mint, burn, access-control, onlyowner, supply

## Root cause

A public `mint` or `burn` without a role check — often left from testing, hidden behind an obscure name (`mintFor`, `issue`, `destroy`), or exposed on a helper/bridge contract — lets anyone inflate supply and dump, or burn other users' balances if the `from` is a parameter. Proxy and satellite contracts are the usual hiding place: the main token is guarded, the minter helper is not.

## Detection

- Grep every mint/burn/issue/destroy entry point across token, helpers, bridges, and proxies; list the guard on each.
- Check burn variants that take an arbitrary `from` without allowance/owner check.
- Verify role admin itself cannot be claimed (uninitialized roles, pattern 15).

## PoC sketch

```solidity
// From a fresh attacker address, call mint(attacker, 1e24).
// Assert balance/supply increased; swap or redeem to show value.
// Control: same call reverts for non-minter on the fixed version.
```

## Fix

Gate mint/burn behind explicit roles (MINTER_ROLE/BURNER_ROLE), burn only caller's balance or with allowance, and remove test minters before deployment. Audit helper contracts as part of the token.

## Audit checklist

1. Every mint/burn entry point listed with its guard?
2. Helper/bridge/proxy minters checked, not just main token?
3. Burn-from requires owner or allowance?
4. No test/debug minter in deployed bytecode?
