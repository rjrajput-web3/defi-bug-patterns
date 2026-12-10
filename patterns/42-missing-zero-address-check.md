# Missing zero-address check on critical setters (irreversible bricking)

Class: access-control
Severity: Medium to High (permanent loss of admin, fees, or funds routing)
Tags: zero-address, setter, owner, bricking, validation

## Root cause

A setter for a critical address — owner, admin, fee recipient,
treasury, oracle, implementation, payout wallet — accepts
`address(0)` without a check. One fat-fingered or front-run call
sets the role to an address nobody controls: ownership can never
be recovered, fees burn forever, withdrawals route to the zero
address, or the upgrade path dies. The severity is not the
missing `require` itself; it is irreversibility. If a second
admin or a recovery path exists, this is a nit. If the zeroed
slot is the only key, the contract is bricked permanently.

## Detection

- Grep: `function set` / `function update` with an `address`
  parameter writing storage — is there a `!= address(0)` check?
  Include constructors and `initialize` functions, where a zero
  argument is easiest to pass by accident.
- Manual: for each critical slot, ask "if this becomes zero,
  who can fix it?" No answer = the finding. Check two-step
  transfer patterns (propose/accept) — they self-protect,
  because the zero address can never accept.
- Check array setters too: a zero entry in a validator, signer,
  or recipient list can break quorum math or burn a share.

## PoC sketch

```solidity
// 1. As owner, call setFeeRecipient(address(0)) (or transfer
//    ownership to zero). Assert it succeeds.
// 2. Trigger a fee-bearing action; assert fees go to address(0)
//    or the action reverts with no recovery path.
// 3. Assert no function can restore a non-zero value (the only
//    authorised caller is now the zero address).
// Control: setter reverts on zero, or two-step transfer leaves
// the old value in place until the new address accepts.
```

## Fix

Reject `address(0)` in every critical setter, constructor, and
initializer. Prefer two-step ownership transfer
(propose then accept) so a typo cannot brick admin rights.
Where zero is a legitimate "disable" value, make disabling an
explicit separate function with its own event, so it can never
happen by accident.

## Audit checklist

1. Every critical address setter rejects zero?
2. Constructor/initializer arguments validated the same way?
3. Ownership transfer is two-step?
4. Array setters reject zero entries?
5. Irreversibility proven: no recovery path after zeroing?
6. Intentional-disable paths are explicit, not a zero accident?

## References

- OpenZeppelin Ownable2Step (two-step transfer rationale);
  recurring audit findings on zero-address bricking of fee and
  admin slots.
