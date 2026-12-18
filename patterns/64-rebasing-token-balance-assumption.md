# Rebasing token balance assumption (shares priced on a moving balance)

Class: token-standards
Severity: High to Critical
Tags: token-standards

## Root cause

Accounting stores a token amount once and treats it as stable, but the token rebases: balances change without transfers (elastic-supply tokens, some liquid-staking tokens in rebasing form). A vault that recorded deposits in raw units, or a lending market that caches collateral balance, drifts from reality at every rebase: positive rebase creates unaccounted surplus the first withdrawer takes, negative rebase leaves recorded claims larger than the actual balance and the last withdrawers get nothing.

## Detection

- List accepted tokens; flag rebasing/elastic ones and wrapper vs raw form (stETH vs wstETH is the canonical pair).
- Search for stored amounts compared against balanceOf later, and share math using raw balances instead of a shares/underlying conversion.
- Check whether totalAssets reads live balanceOf (rebase-aware) or a cached deposit sum (not).
- Look for internal ledgers credited at deposit and debited at withdrawal with no rebase adjustment.

## PoC sketch

Fork test with a mock rebasing token: deposit, rebase down 10%, show recorded claims exceed balance and the final withdrawal reverts or is short; or rebase up and show the first withdrawer captures other depositors' yield. Numbers before/after rebase.

## Fix

Accept only non-rebasing wrappers, or account in shares of the token (convert at deposit/withdrawal using the token's own share rate). Never cache raw balances across time; derive claims from current balance and total shares.

## Audit checklist

1. Invariant stated and checked after every state change?
2. Cached values cannot drift from live balances/indexes?
3. Transfer and partial-exit paths settle accounting?
4. Fork test shows the excess/shortfall in numbers?
