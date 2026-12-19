# Permit front-run griefing (atomic permit-and-act broken by a copied signature)

Class: signature
Severity: Low to Medium
Tags: signature, permit

## Root cause

ERC-2612 permit signatures are public once broadcast: anyone can submit the same permit first. The allowance ends up identical, so no funds move, but a contract that bundles permit plus action in one transaction and reverts when permit fails (nonce already consumed) can be griefed forever: every victim transaction is front-run, the action never executes. Variants: permit in a multicall without try/catch, relayer flows that assume they are the first submitter, deadline so short the retry window closes.

## Detection

- Does the flow call permit and then act atomically, reverting if permit reverts?
- Is there a try/catch around permit, or an allowance check that proceeds if allowance already suffices?
- Who can see the signature before execution: public mempool, relayer, quoted calldata?
- What does repeated griefing cost the victim: a stuck deposit, a missed liquidation, a failed migration?

## PoC sketch

Fork test: victim signs permit; attacker submits the identical permit first (allowance set, nonce consumed); victim's bundled permit-and-deposit transaction reverts. Show the deposit cannot land while the attacker repeats this, and state the honest ceiling: griefing/DoS, not theft.

## Fix

Wrap permit in try/catch and proceed when the resulting allowance already covers the action. Check allowance before and after instead of assuming permit success means first submission. Keep deadlines generous enough for a retry.

## Audit checklist

1. Invariant stated and checked after every state change?
2. Cached values cannot drift from live balances/indexes?
3. Transfer and partial-exit paths settle accounting?
4. Fork test shows the excess/shortfall in numbers?
