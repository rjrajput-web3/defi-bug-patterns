# Delegatecall to a user-controlled address (attacker code in your storage)

Class: external-calls
Severity: Critical (full takeover: owner slot, balances, selfdestruct)
Tags: delegatecall, proxy, arbitrary-call, storage, takeover

## Root cause

`delegatecall` runs the target's code against the caller's storage,
balance, and `msg.sender` context. If the target address (or the
calldata) comes from user input without an allowlist, an attacker
deploys a contract whose function writes the owner slot, drains
tokens, or selfdestructs the victim. The same bug hides behind
"multicall", "execute", "batch", and plugin/module systems where
anyone can register or point at a module. A plain `call` to an
attacker address is usually survivable; `delegatecall` is not,
because the attacker's code inherits your identity.

## Detection

- Grep: `delegatecall` — for each hit, trace where the target
  address and calldata come from. User input, a registry anyone
  can write, or an uninitialised implementation slot are all red.
- Manual: is there an allowlist, and who can add to it? Is the
  function `onlyOwner` / governance-gated in the deployed code,
  not just in the docs?
- Check proxy admin paths: can `upgradeTo` / `setImplementation`
  be reached without the admin key (uninitialised proxy, missing
  modifier on one variant)?
- Library-style delegatecalls (fixed, audited library address)
  are the safe shape — confirm the address is immutable or
  admin-only, never a parameter.

## PoC sketch

```solidity
// Attacker contract with a function that writes slot 0 (owner)
// or transfers the victim's token balance to the attacker.
// 1. Deploy attacker logic contract.
// 2. Call victim.execute(attacker, abi.encodeCall(pwn, ())).
// 3. Assert victim.owner() == attacker, or balance moved.
// Control: same call reverts for a non-allowlisted target, or
// only the admin can reach the delegatecall path.
```

## Fix

Never delegatecall to an address supplied by the caller. Use a
fixed implementation/library address, gate upgrades behind the
admin/governance with a timelock, and allowlist modules with
admin-only registration. If arbitrary external calls are needed,
use plain `call` with value limits and treat the callee as
untrusted. Initialise proxies atomically at deployment.

## Audit checklist

1. Every `delegatecall` target traced to its source?
2. Target immutable, allowlisted, or admin-only — never a parameter?
3. Upgrade/set-implementation paths gated on every variant?
4. Proxy initialised atomically, implementation initialiser locked?
5. Multicall/batch cannot smuggle a delegatecall?
6. PoC writes a privileged slot or moves funds, with a control?

## References

- SWC-112 (delegatecall to untrusted callee); Parity wallet
  incident (uninitialised library, delegatecall takeover);
  OpenZeppelin proxy upgrade guidance.
