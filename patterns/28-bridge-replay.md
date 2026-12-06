# Bridge message replay (same message accepted twice, or on another chain)

Class: bridge
Severity: Critical (double-spend of bridged value)
Tags: bridge, replay, cross-chain, nonce, chain-id, domain-separator

## Root cause

The bridge verifies a relayed message (signature, merkle proof, or
validator quorum) but never binds the message to a single execution:
no per-message nonce marked spent, no destination chain id in the
signed payload, or no domain separator distinguishing chains and
bridge deployments. The same valid message can then be executed twice
on one chain, or replayed verbatim on a second chain / second bridge
instance that shares the validator set, minting or releasing the same
value again. A related variant: the "executed" marker is written to a
different storage slot (or a different contract) than the one the
execution path reads, so the replay check never fires.

## Detection

- Grep: message hashing without `block.chainid`, `address(this)`, a
  domain separator, or a nonce; `executedMessages` / `processed`
  mappings that are written but never read on the execution path.
- Manual: take one valid inbound message and trace it twice through
  the execute function — does the second call revert? Take the same
  signed payload to a sibling chain/deployment — is it accepted there?
- Check the validator-set / signer-set: is it shared across chains
  or bridge versions? If yes, every message needs a chain binding.

## PoC sketch

```solidity
// 1. Observe (or construct on a local fork) one valid inbound message.
// 2. Call execute(message) — succeeds, funds released.
// 3. Call execute(message) again with identical calldata.
//    Assert it reverts. If it succeeds, the same value is released twice.
// 4. Same test with chainId swapped / on a second deployment sharing
//    the validator set.
```

Property/fuzz version: for random valid messages, assert that the
second execution of the same message always reverts, on every chain
the bridge is deployed to.

## Fix

Hash the destination chain id, the bridge contract address, and a
unique nonce into every signed message; mark the nonce spent in the
same transaction that releases funds (checks-effects-interactions,
same storage slot the execution path reads); use EIP-712 with a
domain separator per chain and per deployment.

## Audit checklist

1. Is every inbound message bound to one chain id + one contract?
2. Is the spent marker written before the external call / fund release?
3. Does the execution path read the same marker it writes?
4. Validator set shared across chains or versions? If yes, is the
   binding still unique per chain?
5. Message expiry / nonce reuse after upgrades or redeploys?
6. Does a failed execution leave the nonce unmarked (retryable) or
   marked (bricked)?

## References

- Cross-chain replay issues in bridge audits (missing chain-id binding
  and unmarked nonces leading to double-mint / double-release).
