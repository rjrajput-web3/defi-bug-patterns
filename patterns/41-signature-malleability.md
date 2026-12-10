# Signature malleability (second valid signature for the same message)

Class: signature
Severity: Medium to High (replay where the signature hash is the nullifier)
Tags: ecdsa, malleability, s-value, replay, ecrecover

## Root cause

For every ECDSA signature `(v, r, s)` there is a twin
`(v ^ 1, r, n - s)` that `ecrecover` accepts for the same signer
and message. If a contract marks a signature as spent by storing
`keccak256(signature)` — or uses the signature bytes as a
nullifier, order id, or claim key — the malleated twin is a
"new" signature and the action replays: double claim, double
withdraw, duplicate order fill. The bug is invisible if you only
test with wallet-produced signatures, which always use low `s`.

## Detection

- Grep: `ecrecover`, `ECDSA.recover`, `usedSignatures`,
  `spent[keccak256(` — what exactly is stored as the nullifier?
  Signature bytes/hash is the red flag; message hash or a nonce
  inside the signed payload is the safe shape.
- Manual: does verification enforce low `s`
  (`s <= secp256k1n / 2`) and `v` in {27, 28}? Raw `ecrecover`
  enforces neither.
- Check every replay guard: nonce, deadline, chain id, contract
  address in the signed payload. Malleability only bites when
  the signature itself is the uniqueness key.

## PoC sketch

```solidity
// 1. Sign a claim message; claim once with (v, r, s). Succeeds.
// 2. Build the twin: s2 = N - s, v2 = v == 27 ? 28 : 27.
// 3. Claim again with (v2, r, s2). Assert it succeeds and pays
//    a second time (the nullifier hash differs).
// Control: low-s enforcement, or nullifier = message hash,
// makes step 3 revert.
```

## Fix

Use a vetted library (OpenZeppelin `ECDSA.recover` rejects high
`s`), or enforce `s` in the lower half-order and `v` in {27, 28}
manually. Key replay protection on the message hash plus a nonce
inside the signed payload, never on the signature bytes. Bind
chain id and verifying contract (EIP-712 domain) so twins cannot
cross contexts either.

## Audit checklist

1. Nullifier keyed on message/nonce, not signature bytes?
2. Low-`s` and `v` range enforced on every recover path?
3. Raw `ecrecover` anywhere instead of a vetted library?
4. Signed payload carries nonce, deadline, chain, contract?
5. PoC replays with the malleated twin, with a control?

## References

- EIP-2 (low-s rule); OpenZeppelin ECDSA documentation on
  signature malleability; SWC-117 (signature malleability).
