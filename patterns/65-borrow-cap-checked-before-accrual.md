# Borrow cap checked before interest accrual (cap bypass by stale debt)

Class: lending
Severity: Medium to High
Tags: lending

## Root cause

The market enforces a borrow cap or a per-user debt ceiling, but the check reads debt before accruing interest, or against a cached total that only updates on certain actions. A borrower at the cap keeps accruing past it, and new borrows slip through in the gap between the cached total and real debt. The cap exists to bound bad-debt and oracle-manipulation exposure, so bypassing it silently raises the protocol's risk ceiling.

## Detection

- Find the cap check: is accrueInterest (or the borrow index update) called before it in the same transaction?
- Is totalBorrows a stored value updated only on borrow/repay, while interest grows debt off-ledger between actions?
- Per-user ceilings: checked against principal only, excluding accrued interest?
- Flash-borrow or same-block sequences that borrow, let interest accrue via a manipulated rate, then borrow again against the stale figure.

## PoC sketch

Fork test: fill the market to the cap, advance time / spike utilisation so interest accrues, then borrow more and show total debt above cap with the check passing. State cap, real debt, and excess in numbers.

## Fix

Accrue interest at the start of every state-changing entry point, then check caps against post-accrual debt. Derive totals from the borrow index rather than a separately cached sum that can drift.

## Audit checklist

1. Invariant stated and checked after every state change?
2. Cached values cannot drift from live balances/indexes?
3. Transfer and partial-exit paths settle accounting?
4. Fork test shows the excess/shortfall in numbers?
