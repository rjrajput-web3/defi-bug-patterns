# DeFi Bug Patterns

A searchable database of DeFi smart-contract bug patterns — root cause,
detection, proof sketch, and fix — distilled from disclosed reports, audit
findings, and hands-on challenge work (Damn Vulnerable DeFi, Ethernaut,
Code4rena/Sherlock/Immunefi disclosures).

Checklists get stars; this one is PoC-backed. Every pattern carries the
concrete check that exposes it and the test shape that proves it, so you
can run it against a target in minutes instead of reading theory.

## Quickstart

```bash
git clone https://github.com/rjrajput-web3/defi-bug-patterns.git
cd defi-bug-patterns

# Browse by class
python3 tools/pattern_search.py classes
python3 tools/pattern_search.py list --class flash-loan

# Search
python3 tools/pattern_search.py search donation
python3 tools/pattern_search.py search liquidation

# Read one pattern
python3 tools/pattern_search.py show 03
```

No dependencies — the CLI is stdlib-only Python 3. Or just read the files
in `patterns/`; start from [`INDEX.md`](INDEX.md).

## What's inside

| Path | What it is |
|---|---|
| `patterns/` | 81 patterns across 17 classes, one file each |
| `INDEX.md` | Full table: class, pattern, typical severity |
| `checklists/PRE-AUDIT-CHECKLIST.md` | Run-before-you-report checklist: scope, mitigations, duplicates, proof |
| `tools/pattern_search.py` | Stdlib CLI: list / search / show / classes |
| `tests/` | Unit tests for the CLI |

## Pattern format

Every pattern file follows the same structure:

- **Root cause** — what the bug is, in two lines.
- **Detection** — grep patterns + the manual trace that finds it.
- **PoC sketch** — the Foundry test shape that proves impact in numbers.
- **Fix** — the concrete patch.
- **Audit checklist** — the checks to run on future targets.

## The 17 classes

| Class | Patterns |
|---|---|
| `vault-accounting` | Donation-broken invariants, first-deposit inflation, fee-on-transfer over-credit |
| `lending` | Dust-borrow zero debt, liquidation without post-state check, spot-price collateral |
| `flash-loan` | Arbitrary-call callback, fee charged to receiver, repayment checked on raw balance, callback reentrancy |
| `oracle` | Single-DEX spot price, single-observation TWAP, stale prices, heartbeat ignored |
| `access-control` | `receive()` ownership writes, `tx.origin` auth, uninitialised owner, zero-address bricking |
| `signature` | Unsigned metadata, refund-without-invalidation replay, Merkle duplicate leaves, malleability twins |
| `reentrancy` | Call-before-update, broken transient guard, deferred claimed-bitmap |
| `rounding-precision` | Scaled-vs-display mismatch, reward-per-token truncation, per-item floor vs aggregate |
| `governance` | Flash-loan voting (no snapshot at proposal creation) |
| `proxy-upgradeability` | Storage collisions, uninitialized implementation |
| `amm` | Invariant rounding in the trader's favor, slippage/deadline not enforced, front-runnable price updates |
| `bridge` | Message replay across chains |
| `staking` | Exit-queue DoS, reward dilution via late joiner |
| `external-calls` | Unchecked low-level call return value, delegatecall to user-controlled address |
| `token-standards` | ERC-20 approve race condition, unchecked transfer return value, allowance not decremented |
| `denial-of-service` | Unbounded-loop gas griefing |
| `time-and-randomness` | Block.timestamp dependence, miner-manipulable deadlines and randomness |

## House rules for using these patterns

- A pattern match is a **lead**, not a finding. Prove impact with a
  working PoC before reporting anything.
- Hunt mitigations across the full flow: another layer may already block
  the attack. Blocked = no report.
- Check duplicates (audits, disclosed reports, known issues) before
  drafting.
- Local fork or clean-room replica only. Never exploit on mainnet, never
  touch real users' funds.

## License

MIT — see [LICENSE](LICENSE). Use only on assets you own or are authorized
to test (in-scope bug-bounty programs, your own infrastructure, CTFs).
