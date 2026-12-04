# External call before state update (classic reentrancy)

Class: reentrancy
Severity: Critical (drain)
Tags: reentrancy, cei, withdraw, callback

## Root cause

`withdraw()` sends funds (external call) before decrementing the
caller's balance. The recipient's `receive()`/`fallback()` (or a token
hook) reenters `withdraw()` while the balance still shows the old
amount, repeating until the contract is drained. Checks-effects-
interactions violated: effect (balance update) happens after interaction
(the call).

## Detection

- Grep: `.call{value:`, `transfer`, `send`, token transfers with hooks
  (ERC-777/ERC-1155 callbacks) ordered before balance/ledger updates.
- Manual: for every external call, list state read before and written
  after. If a reentered call would observe stale state, the pattern is
  live. Cross-function reentrancy: a different function sharing the same
  stale state counts too.

## PoC sketch

```solidity
contract Attacker {
    function attack() external { target.withdraw(); }
    receive() external payable {
        if (address(target).balance > 0) target.withdraw(); // reenter
    }
}
// Assert attacker ends with more than their deposited balance.
```

## Fix

Checks-effects-interactions: update state before the call. Add a
reentrancy guard on value-moving functions. Prefer pull-payments where
feasible.

## Audit checklist

1. Order check on every value-moving function (state before call?).
2. Read-only reentrancy: view functions consumed by other protocols
   during the callback (price/accounting reads mid-update).
3. Token-hook surfaces: ERC-777, ERC-1155, ERC-721 safe transfers.
4. Test with a malicious receiver, not just a second EOA call.

## References

- Solidity docs: checks-effects-interactions pattern.
- The DAO (2016) — original instance of this pattern.
