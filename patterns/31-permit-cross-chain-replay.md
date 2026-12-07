# Permit signature replay across chains (domain separator not chain-bound)

Class: signature
Severity: High to Critical (unauthorized token spend on another chain/fork)
Tags: signature, permit, eip-2612, eip-712, replay, cross-chain, domain-separator

## Root cause

A `permit` (EIP-2612) or other EIP-712 signature flow builds its domain
separator with a hardcoded or deployment-time `chainId`, or omits
`chainId` from the signed struct entirely, and the nonce is not
scoped to the chain either. The same token contract (same address,
same bytecode) deployed on two chains — or the same chain after a
hard fork — then accepts the same signature twice. An attacker who
observes a permit on chain A replays it on chain B and drains the
victim's allowance there, spending tokens the victim never approved
on that chain. A related variant: the contract caches the domain
separator at deploy time and never rebuilds it, so after a fork the
old separator stays valid and pre-fork signatures remain usable.

## Detection

- Grep: `permit`, `DOMAIN_SEPARATOR`, `EIP712`, `ecrecover` /
  `ECDSA.recover`; check whether `block.chainid` is read live on
  every call or only cached in the constructor.
- Manual: is the domain separator rebuilt when `block.chainid`
  changes (OpenZeppelin's `_domainSeparatorV4()` pattern)? Is the
  nonce incremented per use and scoped per chain? Is the same
  contract address deployed on multiple chains with the same
  `name`/`version`?
- Check: does `permit` verify the deadline and the spender, or can
  a replayed signature set an arbitrary spender with a huge value?

## PoC sketch

```solidity
// 1. Victim signs a permit for spender S on chain A (chainId 1).
// 2. On a fork/chain B (same contract address, same code), attacker
//    submits the identical (v, r, s) to permit().
// 3. Assert permit() succeeds and allowance(victim, S) == value on
//    chain B, although the victim never signed anything there.
```

Property/fuzz version: for random chainIds, assert a signature valid
on one chainId is rejected on every other chainId.

## Fix

Build the domain separator from the live `block.chainid` on every
call (never cache it without a chainId check); include `chainId`
in the signed struct where the standard allows it; scope nonces per
chain; use OpenZeppelin's EIP-712 base, which rebuilds the separator
when the chain id changes. For contracts already deployed with a
cached separator, migrate allowances or add an explicit chain check
in `permit`.

## Audit checklist

1. Domain separator rebuilt live from `block.chainid`?
2. Nonce scoped per chain, incremented on every use?
3. Same contract address live on multiple chains/forks?
4. Deadline enforced, spender/value match what was signed?
5. `ecrecover` malleability handled (low-s, v in {27, 28})?
6. Fork scenario tested: signature from chain A replayed on chain B?

## References

- EIP-2612 / EIP-712 domain separator rules; cross-chain permit
  replay findings in audit reports (cached separator + multi-chain
  deployment of the same contract address).
