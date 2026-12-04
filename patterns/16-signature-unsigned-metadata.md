# Unsigned metadata appended to a signature

Class: signature
Severity: High (validity-window / parameter tampering)
Tags: signature, eip-712, ecrecover, replay, metadata

## Root cause

Fields are parsed out of the signed blob (validity window
`validUntil`/`validAfter`, deadline, nonce, chain id) but never included
in the hashed message. The contract recovers the signer from a hash over
only part of the data, so any relayer can mutate the unsigned fields —
extend an expiry, change a deadline — while the same signature still
verifies.

## Detection

- Grep: `ecrecover`, `ECDSA.recover`, signature slicing
  (`signature[:65]`, suffix parsing), fields read from calldata/signature
  outside the digest.
- Manual: list every field the contract reads from the signed blob and
  check each one is inside the signed hash (EIP-712 domain, nonce,
  deadline, window, chainId, contract address).

## PoC sketch

```solidity
// Sign once with validUntil = T. Submit with validUntil = T + 30 days
// (same 65-byte signature, mutated suffix).
// Assert: signature still recovers owner and execution succeeds.
```

Mutate each metadata field one at a time; any field whose mutation still
verifies is unauthenticated.

## Fix

Hash all parsed fields together (EIP-712 typed data with domain
separator binding chainId + verifying contract). Never parse
security-relevant data from outside the digest.

## Audit checklist

1. Field-by-field: parsed vs hashed — diff the two lists.
2. Mutation test per field (sign once, mutate, re-verify).
3. Domain binding: chainId and contract address in the digest?
4. Cross-chain / cross-contract replay with the same signature?

## References

- EIP-712 typed structured data hashing.
- Disclosed account-abstraction reports on unsigned validity windows.
