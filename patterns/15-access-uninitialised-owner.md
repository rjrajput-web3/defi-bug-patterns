# Uninitialised owner / typo'd constructor / re-runnable initializer

Class: access-control
Severity: Critical (takeover)
Tags: access-control, constructor, initializer, proxy

## Root cause

Three forms, one family: the privileged role was never actually set at
deployment. (a) Legacy typo: a function named almost-but-not-exactly like
the contract (lookalike characters) is a public function anyone can call
to set `owner`. (b) `owner` reads `address(0)` on a live contract because
no constructor ran. (c) Proxy `initialize()` left callable (no
`initializer` guard, or implementation uninitialised) — first caller
becomes owner.

## Detection

- Grep: constructor name vs contract name character by character;
  `initialize` functions and their guards; `owner` slot reads on-chain.
- Manual: read the deployed `owner`/admin storage. `address(0)` on a
  supposedly-owned contract means no constructor ran. For proxies, check
  both proxy and implementation initialisation state.

## PoC sketch

```solidity
assertEq(target.owner(), address(0));   // or call the typo'd "constructor"
target.Fal1out();                        // public function sets owner
assertEq(target.owner(), attacker);
target.collectAllocations();             // drain
```

For proxies: call `initialize(attacker)` on the uninitialised instance.

## Fix

Use the `constructor` keyword (modern Solidity removes the typo class);
initialise atomically at deployment; guard initializers
(`Initializable`) and initialise implementations too.

## Audit checklist

1. Verify every "constructor" really runs at deploy.
2. Read deployed owner/admin slots; zero is a red flag.
3. Enumerate all public functions writing owner/admin, including
   lookalikes and initializers.
4. For proxies: implementation initialised? `initialize` callable twice?

## References

- Ethernaut, "Fallout" — canonical typo form of this pattern.
- OpenZeppelin upgradeable-contracts initialization guidance.
