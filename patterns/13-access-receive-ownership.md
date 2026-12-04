# receive()/fallback writes a privileged role with weaker checks

Class: access-control
Severity: Critical (ownership takeover, drain)
Tags: access-control, receive, fallback, owner

## Root cause

The intended ownership path is hard (e.g. out-contribute the owner), but
`receive()` or `fallback()` also writes `owner = msg.sender` under much
weaker conditions (any prior contribution + 1 wei sent directly). One
tiny contribution plus a direct transfer takes ownership; `withdraw()`
then drains the contract. Privileged writes hide in functions reviewers
skim past.

## Detection

- Grep: assignments to `owner`/`admin`/role storage across ALL functions,
  including `receive`, `fallback`, and initializers.
- Manual: enumerate every state-changing path, including the ones with
  no selector. Compare each privileged write's conditions against the
  intended path — the weakest one is the real access control.

## PoC sketch

```solidity
target.contribute{value: 1 wei}();
(bool ok,) = address(target).call{value: 1 wei}(""); // triggers receive()
assertEq(target.owner(), attacker);
target.withdraw(); // drain
```

## Fix

Remove privileged writes from `receive()`/`fallback()`, or apply the
same conditions as the intended path. Prefer explicit, single-path role
management (e.g. two-step ownership transfer).

## Audit checklist

1. List every write to privileged storage, including receive/fallback.
2. Rank paths by condition strength; test the weakest.
3. Check initializer/reinitializer paths the same way.
4. Combine two cheap calls — takeover chains are usually 2 steps.

## References

- Ethernaut, "Fallback" — canonical form of this pattern.
