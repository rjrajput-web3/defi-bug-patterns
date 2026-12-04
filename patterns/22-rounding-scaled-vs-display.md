# Scaled internal units vs display units mismatch

Class: rounding-precision
Severity: High (value leak per operation, compounding)
Tags: rounding, scaled, display, precision, muldiv

## Root cause

The protocol keeps internal balances in scaled units (shares, index-based
amounts, ray/wad conversions) and converts to token ("display") units at
the boundary. If the conversion rounds the wrong way — or the two sides
use different scales — each operation leaks a small amount in the user's
favor (or the protocol's). One wei is noise; looped N times risk-free,
it drains reserves, inflates shares, or erases debt.

## Detection

- Grep: every `/`, `mulDiv`, cast, and scale conversion (`1e18`, `1e27`,
  index math). Note the intended rounding direction per conversion.
- Manual: build the conversion table: which functions round up, which
  down, and who benefits. A cycle (deposit→withdraw, borrow→repay) whose
  roundings both favor the user is a money printer.

## PoC sketch

```solidity
uint256 start = token.balanceOf(attacker);
for (uint256 i = 0; i < 1000; i++) {
    vault.deposit(1, attacker);            // dust in
    vault.redeem(vault.balanceOf(attacker), attacker); // dust out
}
assertGt(token.balanceOf(attacker), start); // value created from nothing
```

Also fuzz round-trips: `out <= in` must hold for all amounts.

## Fix

Round consistently in the protocol's favor: debt up, collateral/shares
down (or use `mulDiv` with explicit rounding modes). Add minimum amounts
where truncation dominates. Property-test round-trips.

## Audit checklist

1. Conversion table with rounding direction per boundary.
2. Boundary amounts: 1 wei, scale ± 1, first-ever operation.
3. Dust loops (100–1000 iterations) on every cycle.
4. Fuzz: round-trip never creates value; debt never decreases unpaid.

## References

- OpenZeppelin Math `mulDiv` rounding-mode documentation.
- Disclosed vault/lending reports on scaled-vs-display mismatches.
