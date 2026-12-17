# Bridge message replay across forks (chain-id not bound to message)

Class: bridge
Severity: Critical
Tags: bridge, replay, fork, chain-id, domain-separator

## Root cause

Pattern 28 covers the same message accepted twice on one chain.
This is the fork variant: a chain splits (hard fork, or a
testnet/mainnet pair sharing contracts), and a message signed or
proven on one side verifies on the other because the signed
payload does not bind the chain id, or binds a chain id read
once at deployment and cached forever. The classic case is a
cached DOMAIN_SEPARATOR: computed in the constructor with the
pre-fork chain id, never recomputed, so signatures stay valid on
both forks. On a bridge that means a deposit proven on fork A
mints again on fork B, where the backing never arrived.

## Detection

- Find where the message hash is built: does it include
  block.chainid read at verification time, the source and
  destination chain ids, and the bridge contract address?
- Cached domain separator: stored in an immutable or set once in
  initialize/constructor with no chain-id change check
  (recompute if block.chainid != cachedChainId)?
- Replay registry keyed by message hash only, shared assumptions
  across deployments on sibling chains with the same address
  (CREATE2 same-address deployments make this realistic).
- Testnet rehearsals: same validator set and message format on a
  test deployment whose proofs verify on mainnet.

## PoC sketch

```solidity
// Fork the chain state at block N into two environments.
// Relay a valid deposit message on fork A: mint succeeds.
// Relay the identical message + proof on fork B.
// Assert: second mint also succeeds = unbacked supply on B.
// Fixed version: chain id in hash makes B reject the proof.
```

## Fix

Bind every message to source chain id, destination chain id,
bridge address, and a nonce; read block.chainid at verification
time. For EIP-712, recompute the domain separator when the chain
id changes instead of caching it blindly. Keep the replay
registry per deployment and never share validator trust across
test and production deployments.

## Audit checklist

1. Message hash binds both chain ids + bridge address + nonce?
2. Domain separator recomputed on chain-id change, not frozen?
3. Same-address deployments on sibling chains cannot cross-verify?
4. Test deployment proofs worthless on production?
