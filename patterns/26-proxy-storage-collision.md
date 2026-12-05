# Proxy/implementation storage collision or uninitialized implementation

Class: proxy-upgradeability
Severity: Critical (upgrade takeover, implementation destruction)
Tags: proxy, storage, upgrade, delegatecall, initializer

## Root cause

Two related failures. (1) A hand-rolled proxy stores admin/implementation
in regular slots (0, 1, ...) that the implementation's own variables
also use, so implementation writes overwrite the proxy's upgrade
pointers. (2) The implementation contract itself is deployed without
disabling its initializer, so anyone can initialize the implementation
directly, become its owner, and — where it exposes upgrade or
self-destruct paths — brick or hijack every proxy pointing at it.

## Detection

- Grep: proxy contracts not using EIP-1967 slots
  (`0x360894...` implementation, `0xb53127...` admin); implementation
  `initialize()` without `_disableInitializers()` in its constructor.
- Manual: diff storage layouts of proxy vs implementation and of
  implementation v1 vs v2. Call `initialize` on the bare implementation
  address on a fork — does it succeed?

## PoC sketch

```solidity
// On fork: implementation.initialize(attacker) -> owner == attacker.
// Then, if exposed: upgradeToAndCall / selfdestruct via implementation.
// Assert proxy now points at attacker logic or is bricked.
```

Control: same call on the proxy (already initialized) must revert.

## Fix

EIP-1967 unstructured storage for proxy slots, `_disableInitializers()`
in the implementation constructor, storage-layout diffing in CI for
every upgrade, and upgrade authority behind timelock + multisig.

## Audit checklist

1. EIP-1967 slots used for implementation/admin/beacon?
2. Implementation initializer disabled at deployment?
3. Storage layout append-only across versions (no reordering)?
4. Who can upgrade, and is there a timelock?
5. `delegatecall` targets fixed/whitelisted, never user-supplied?

## References

- Parity multisig library self-destruct (2017) and repeated audit
  findings on uninitialized implementations.
