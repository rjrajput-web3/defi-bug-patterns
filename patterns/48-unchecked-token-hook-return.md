# Unchecked token-hook / callback return (failed hook recorded as success)

Class: external-calls
Severity: High (accounting credits a transfer that never settled)
Tags: erc777, erc1363, hook, callback, unchecked-return, tokensreceived

## Root cause

ERC-777 `tokensReceived`, ERC-1363 `onTransferReceived`, and similar hooks must return a magic value (or not revert) for the transfer to count. Code that calls the hook and ignores its return — or credits the deposit before/without checking hook success — records value that never settled, or lets a rejecting receiver keep credited shares. It is pattern 43's cousin: the transfer call succeeded, the settlement signal was ignored.

## Detection

- Grep hook calls (`tokensReceived`, `onTransferReceived`, `onERC721Received`): is the return value/magic checked?
- Trace credit order: shares/balance credited before hook result known?
- Check try/catch wrappers that swallow hook reverts and continue accounting.

## PoC sketch

```solidity
// Receiver hook returns wrong magic / reverts.
// Deposit via hook token; assert shares credited anyway.
// Control: fixed version reverts or credits zero on bad magic.
```

## Fix

Check hook return magic exactly, credit only after successful settlement, and let hook reverts propagate (no swallow-and-continue in accounting paths).

## Audit checklist

1. Hook return/magic checked on every callback?
2. Credit happens only after settlement confirmed?
3. Try/catch does not swallow hook failure into accounting?
4. Bad-magic receiver test present?
