# Merkle multiproof accepts duplicate leaf indices

Class: signature
Severity: High (fake supermajority / inflated claims)
Tags: merkle, multiproof, proof, voting, airdrop

## Root cause

Multiproof verification (`verifyMultiProof` and hand-rolled variants)
does not enforce that leaf indices are distinct (or sorted/unique). One
real leaf can be presented N times with the same proof path, proving N
fake memberships — faking a supermajority in voting, inflating airdrop
weight, or multiplying a claim.

## Detection

- Grep: `multiProof`, `verifyMultiProof`, custom Merkle loops over
  `leaves[]`/`indices[]` without uniqueness checks.
- Manual: does verification require strictly increasing indices? Does
  the caller count `leaves.length` as weight/votes without dedup?

## PoC sketch

```solidity
bytes32[] memory leaves = new bytes32[](3);
leaves[0] = leaves[1] = leaves[2] = realLeaf; // same leaf 3x
bool ok = verifier.verifyMultiProof(root, leaves, proof, flags);
assertTrue(ok); // one membership counted as three
```

Then show the downstream effect: vote weight 3x, or claim paid 3x.

## Fix

Enforce strictly increasing (unique) leaf indices in verification, or
deduplicate in the caller and count distinct leaves only. Prefer audited
libraries with the uniqueness property documented.

## Audit checklist

1. Multiproof path: uniqueness enforced where?
2. Single-proof loops: can the same leaf be claimed in two iterations?
3. Downstream counting: weight derived from array length?
4. Test duplicate-leaf and duplicate-index submissions.

## References

- OpenZeppelin MerkleProof multiproof documentation and caveats.
- Disclosed governance/airdrop reports on duplicate-leaf proofs.
