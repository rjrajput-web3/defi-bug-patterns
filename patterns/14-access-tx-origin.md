# tx.origin used for authentication

Class: access-control
Severity: High (phishing/relay bypass)
Tags: access-control, tx-origin, phishing, msg-sender

## Root cause

Authorization checks `tx.origin` (e.g. `require(tx.origin == owner)` or
the inverted `tx.origin != msg.sender` idiom). `tx.origin` is the EOA
that started the transaction, never the immediate caller. Any
intermediate contract satisfies `tx.origin != msg.sender`, and a victim
tricked into calling an attacker contract authorises the attacker's
calls with the victim's origin.

## Detection

- Grep: `tx.origin` anywhere in auth, ownership, or allowlist logic.
- Manual: if it appears outside a deliberate anti-contract check (and
  even then treat as suspect), the check is bypassable with one relay
  contract. Note it also breaks legitimate contract wallets/multisigs.

## PoC sketch

```solidity
contract Relay {
    function attack(Target t, address newOwner) external {
        t.changeOwner(newOwner); // tx.origin = victim EOA, msg.sender = Relay
    }
}
```

Victim calls `Relay.attack(...)` once (phishing); ownership moves.

## Fix

Authenticate with `msg.sender` and role checks on `msg.sender`. Never
use `tx.origin` for authorization.

## Audit checklist

1. Grep every codebase for `tx.origin` — flag until proven otherwise.
2. Test with a one-function relay contract.
3. Check `msg.sender == tx.origin` anti-bot checks for wallet breakage.
4. Same family: identity derived from calldata suffixes (forwarder
   `_msgSender()`) reachable via multicall/delegatecall.

## References

- Ethernaut, "Telephone" — canonical form of this pattern.
- Solidity docs on `tx.origin` deprecation for authentication.
