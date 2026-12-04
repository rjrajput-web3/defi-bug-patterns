# Pre-Audit Checklist

Run this before calling any pattern match a finding. A pattern is a lead;
this checklist turns leads into reports that survive triage.

## 0. Scope and rules (before any testing)

- [ ] Program scope, out-of-scope list, and severity table read and noted.
- [ ] Submission fee verified on the live form (free vs credit-gated).
- [ ] Automated-scanning and rate-limit rules noted. Nothing forbidden runs.
- [ ] Deployed code identified: live address + chain, source matches what runs.

## 1. Pattern match → hypothesis

- [ ] Pattern file read; root cause restated in one sentence for THIS target.
- [ ] Detection greps run; hits recorded with file + line.
- [ ] Attacker model written down: who, what they hold, what it costs,
      what they gain — inside the program's threat model.

## 2. Mitigation hunt (compulsory)

- [ ] Full flow traced: where input comes from, everywhere it is used,
      everywhere value moves.
- [ ] Every other layer checked for a block: access control, hash binding,
      signature checks, caps, pauses, off-chain guards.
- [ ] If another layer blocks the attack end-to-end: stop. No report.

## 3. Proof

- [ ] Working PoC runs (clean-room replica or local fork). Real impact
      asserted in numbers: funds, shares, debt, state.
- [ ] PoC run 3 times, all pass. Exact command + raw output recorded.
- [ ] Control test passes (honest flow works) — the bug is the bug,
      not a broken mock.
- [ ] If a fix exists on another branch: exploit passes on vulnerable,
      fails on fixed, control passes on both.
- [ ] Commit SHA recorded. Bug confirmed present in the deployed release.

## 4. Duplicate and design checks

- [ ] Audit reports, disclosed reports, known-issues lists searched.
- [ ] Intended-design check: is the behavior documented or expected?
      Documented = no report.
- [ ] Marginal-impact question: if this bug did not exist, does the
      attacker already have a bigger attack? Yes = no report.

## 5. Score before drafting

- [ ] Impact (1–5), Proof (1–5), Duplicate-risk (1–5, low is better).
- [ ] Only Impact 4+ and Proof 4+ proceed. Low/Informational = no report
      (unless the program pays for Low with zero submission cost).
- [ ] Every claim in the draft maps to an assertion in the PoC.
- [ ] Limitations and preconditions that pull severity down are included,
      not hidden.
