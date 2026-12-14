# Read-only reentrancy (view functions lie mid-callback)

Class: reentrancy
Severity: High to Critical
Tags: reentrancy, read-only, view, get_virtual_price, callback

## Root cause

A protocol exposes a view (price, exchange rate, total assets) that other contracts trust, but during a callback (token hook, ETH receive, flash-loan callback) the underlying state is temporarily inconsistent: balances moved, shares not yet burned, reserves half-updated. The view itself cannot be re-entered for state change, yet an attacker reads the lying view from inside the callback and trades against a victim protocol that prices from it.

## Detection

- List every view other protocols might price from: virtual price, exchange rate, share price, reserves.
- Find callback points (hooks, receive, flash-loan, liquidation) where state is mid-update.
- From inside a callback, read the view and compare with before/after values.
- Check whether the reentrancy guard also covers view functions (often it does not).

## PoC sketch

```solidity
// In a token-hook callback during remove_liquidity, read
// pool.get_virtual_price(); assert it deviates > X% from the
// settled value; borrow against the inflated price in a mock
// lending market. Control: guarded view reverts mid-callback.
```

## Fix

Apply the reentrancy guard to price-bearing views too, or update all state before any external call so views never observe a half-settled state. Document which views are safe to price from.

## Audit checklist

1. Price-bearing views identified?
2. Callback points where state is inconsistent mapped?
3. View read inside callback compared with settled value?
4. Guard covers views, or state fully updated before calls?
