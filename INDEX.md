# Pattern Index

87 patterns across 17 classes. Severity is the typical range when the
pattern is exploitable as described — always prove impact on the actual
target before claiming it.

## vault-accounting

| ID | Pattern | Typical severity |
|---|---|---|
| 01 | [Vault donation breaks a strict share/balance invariant](patterns/01-vault-donation-invariant.md) | High (permanent DoS) to Critical |
| 02 | [First-deposit inflation and virtual-offset inversion](patterns/02-vault-first-deposit-inflation.md) | High to Critical |
| 03 | [Escrow credited from requested amount, not amount received](patterns/03-vault-fee-on-transfer-overcredit.md) | High to Critical |
| 54 | [ERC-4626 preview vs actual mismatch (previewDeposit lies)](patterns/54-erc4626-preview-mismatch.md) | Medium to High |
| 57 | [Tokens locked in contract with no rescue path](patterns/57-tokens-locked-no-rescue.md) | Medium to High |
| 62 | [Vault cached totalAssets goes stale (shares priced on old balance)](patterns/62-vault-cached-total-assets-staleness.md) | High |
| 71 | [Share-price donation via skim (excess balance harvested by the next caller)](patterns/71-share-price-donation-skim.md) | Medium to High |
| 76 | [ERC-4626 inflation via fee token (deposit credited gross, vault receives net)](patterns/76-erc4626-inflation-fee-token.md) | High to Critical |
| 82 | [ERC-4626 fee-on-exit double charge (fee taken in shares and again in assets)](patterns/82-erc4626-fee-on-exit-double-charge.md) | Medium to High |
| 85 | [Vault share lockup bypass (locked shares moved or redeemed early via a second path)](patterns/85-vault-share-lockup-bypass.md) | High |

## lending

| ID | Pattern | Typical severity |
|---|---|---|
| 04 | [Dust borrow records zero debt (scaled-vs-display mismatch)](patterns/04-lending-dust-borrow-zero-debt.md) | High to Critical |
| 05 | [Liquidation validates pre-state only (no post-state health check)](patterns/05-lending-liquidation-no-postcheck.md) | Medium to High |
| 60 | [Liquidation close factor / bonus uncapped (whole position seized)](patterns/60-liquidation-close-factor-uncapped.md) | Medium to High |
| 06 | [Single-pool spot price used as lending collateral price](patterns/06-lending-spot-price-collateral.md) | Critical |
| 65 | [Borrow cap checked before interest accrual (cap bypass by stale debt)](patterns/65-borrow-cap-checked-before-accrual.md) | Medium to High |
| 70 | [Liquidation bonus paid in the wrong asset (bonus priced in debt, seized in collateral)](patterns/70-liquidation-bonus-wrong-asset.md) | Medium to High |
| 73 | [Signed intent / keeper order expiry not enforced (stale order executed at a moved price)](patterns/73-intent-order-expiry-not-enforced.md) | Medium to High |
| 79 | [Liquidation auction priced on a stale start price (collateral sold below market)](patterns/79-liquidation-auction-stale-price.md) | High |
| 84 | [Lending kink-rate manipulation (utilisation pushed over the kink to spike borrow rates)](patterns/84-lending-kink-rate-manipulation.md) | Medium to High |

## flash-loan

| ID | Pattern | Typical severity |
|---|---|---|
| 07 | [Flash loan with an arbitrary call (pool executes attacker calldata)](patterns/07-flashloan-arbitrary-call.md) | Critical |
| 08 | [Fixed flash-loan fee charged to the receiver, not the caller](patterns/08-flashloan-fee-to-receiver.md) | High |
| 09 | [Flash-loan repayment checked on raw balance only (deposit-back)](patterns/09-flashloan-repay-raw-balance.md) | Critical |
| 49 | [Flash-loan callback reentrancy (state read mid-loan)](patterns/49-flashloan-callback-reentrancy.md) | High to Critical |

## oracle

| ID | Pattern | Typical severity |
|---|---|---|
| 10 | [Single-DEX spot price as pricing oracle](patterns/10-oracle-single-dex-spot.md) | High to Critical |
| 11 | [TWAP with a single observation is a spot price](patterns/11-oracle-twap-single-observation.md) | High |
| 12 | [Stale oracle price accepted without freshness checks](patterns/12-oracle-stale-price.md) | High |
| 29 | [Oracle decimals mismatch (feed scale assumed, not read)](patterns/29-oracle-decimals-mismatch.md) | High to Critical |
| 50 | [Price-feed heartbeat ignored (staleness window wider than the feed)](patterns/50-oracle-heartbeat-ignored.md) | High |
| 53 | [L2 sequencer uptime feed ignored (stale price after sequencer restart)](patterns/53-sequencer-uptime-ignored.md) | High |
| 56 | [Oracle deviation check missing (one bad print reprices everything)](patterns/56-oracle-deviation-check-missing.md) | High to Critical |
| 58 | [Unchecked oracle answer sign (negative price cast to huge uint)](patterns/58-oracle-negative-answer.md) | High to Critical |
| 72 | [Oracle round id not checked (incomplete round accepted as final)](patterns/72-oracle-round-id-not-checked.md) | Medium to High |

## access-control

| ID | Pattern | Typical severity |
|---|---|---|
| 13 | [receive()/fallback writes a privileged role with weaker checks](patterns/13-access-receive-ownership.md) | Critical |
| 14 | [tx.origin used for authentication](patterns/14-access-tx-origin.md) | High |
| 15 | [Uninitialised owner / typo'd constructor / re-runnable initializer](patterns/15-access-uninitialised-owner.md) | Critical |
| 42 | [Missing zero-address check on critical setters (irreversible bricking)](patterns/42-missing-zero-address-check.md) | Medium to High |
| 47 | [Missing access control on mint/burn (anyone prints or destroys supply)](patterns/47-missing-access-control-mint-burn.md) | Critical |

## signature

| ID | Pattern | Typical severity |
|---|---|---|
| 16 | [Unsigned metadata appended to a signature](patterns/16-signature-unsigned-metadata.md) | High |
| 17 | [Refund/cancel path doesn't invalidate the spent credential](patterns/17-signature-refund-replay.md) | High |
| 18 | [Merkle multiproof accepts duplicate leaf indices](patterns/18-signature-merkle-duplicate-leaf.md) | High |
| 31 | [Permit signature replay across chains (domain separator not chain-bound)](patterns/31-permit-cross-chain-replay.md) | High to Critical |
| 41 | [Signature malleability (second valid signature for the same message)](patterns/41-signature-malleability.md) | Medium to High |
| 46 | [Permit deadline not enforced (expired signature still valid)](patterns/46-permit-deadline-not-enforced.md) | Medium to High |
| 55 | [Signature nonce not incremented (one signature, unlimited replay)](patterns/55-signature-nonce-not-incremented.md) | High to Critical |
| 67 | [Permit front-run griefing (atomic permit-and-act broken by a copied signature)](patterns/67-permit-front-run-griefing.md) | Low to Medium |
| 81 | [Permit2 allowance expiry not enforced (expired allowance still spendable)](patterns/81-permit2-allowance-expiry.md) | Medium to High |

## reentrancy

| ID | Pattern | Typical severity |
|---|---|---|
| 19 | [External call before state update (classic reentrancy)](patterns/19-reentrancy-call-before-update.md) | Critical |
| 20 | [Hand-rolled reentrancy guard that reads/writes different slots](patterns/20-reentrancy-broken-transient-guard.md) | High |
| 21 | [Deferred claimed-bitmap write (batch claim replay in one call)](patterns/21-reentrancy-deferred-claimed-bitmap.md) | High to Critical |
| 33 | [Token-hook reentrancy (ERC-777 / ERC-1363 callbacks before state update)](patterns/33-token-hook-reentrancy.md) | High to Critical |
| 34 | [Cross-function reentrancy via shared state](patterns/34-cross-function-reentrancy.md) | High to Critical |
| 52 | [Read-only reentrancy (view functions lie mid-callback)](patterns/52-read-only-reentrancy.md) | High to Critical |

## rounding-precision

| ID | Pattern | Typical severity |
|---|---|---|
| 22 | [Scaled internal units vs display units mismatch](patterns/22-rounding-scaled-vs-display.md) | High |
| 23 | [Reward-per-token truncation starves stakers](patterns/23-rounding-reward-per-token-truncation.md) | Medium to High |
| 24 | [Per-item floor rounding vs aggregate liability](patterns/24-rounding-per-item-floor-vs-aggregate.md) | Medium to High |

## governance

| ID | Pattern | Typical severity |
|---|---|---|
| 25 | [Governance voting power read at execution time (flash-loan voting)](patterns/25-governance-flashloan-voting.md) | Critical |
| 32 | [Governance timelock bypass (proposal lifecycle sequencing)](patterns/32-governance-timelock-bypass.md) | High to Critical |
| 59 | [Governance proposal executed twice (no executed flag / queue replay)](patterns/59-governance-proposal-executed-twice.md) | High to Critical |
| 74 | [Governance quorum read from live supply (quorum shrinks or grows after voting opens)](patterns/74-governance-quorum-snapshot-manipulation.md) | High to Critical |
| 87 | [Governance delegation snapshot mismatch (delegated power counted at vote time, not proposal snapshot)](patterns/87-governance-delegation-snapshot.md) | High |

## proxy-upgradeability

| ID | Pattern | Typical severity |
|---|---|---|
| 26 | [Proxy/implementation storage collision or uninitialized implementation](patterns/26-proxy-storage-collision.md) | Critical |

## amm

| ID | Pattern | Typical severity |
|---|---|---|
| 27 | [AMM invariant checked with rounding in the trader's favor](patterns/27-amm-invariant-rounding.md) | High to Critical |
| 36 | [Swap slippage / deadline not enforced (attacker sets the price)](patterns/36-swap-slippage-deadline.md) | Medium to High |
| 45 | [Front-runnable price update (sandwichable oracle / quote)](patterns/45-front-runnable-price-update.md) | High to Critical |
| 61 | [Zap / add-liquidity slippage not enforced (LP minted at attacker price)](patterns/61-zap-liquidity-slippage-missing.md) | Medium to High |
| 69 | [AMM tick-boundary fee misaccounting (fees credited to the wrong range)](patterns/69-amm-tick-boundary-fee-misaccounting.md) | Medium to High |
| 75 | [Fee-on-transfer token in an AMM pair (reserves credited with the requested amount)](patterns/75-fee-on-transfer-amm-reserves.md) | High to Critical |

## bridge

| ID | Pattern | Typical severity |
|---|---|---|
| 28 | [Bridge message replay (same message accepted twice, or on another chain)](patterns/28-bridge-replay.md) | Critical |
| 63 | [Bridge message replay across forks (chain-id not bound to message)](patterns/63-bridge-message-replay-across-forks.md) | Critical |
| 77 | [Bridge validator threshold change without in-flight message protection](patterns/77-bridge-validator-threshold-change.md) | High to Critical |
| 83 | [Bridge message expiry not enforced (stale message executed at a moved state)](patterns/83-bridge-message-expiry-not-enforced.md) | High |
| 86 | [Bridge relayer fee griefing (relayer fee claimed without delivery, or delivery blocked to extract fees)](patterns/86-bridge-relayer-fee-griefing.md) | Medium to High |

## staking

| ID | Pattern | Typical severity |
|---|---|---|
| 30 | [Staking exit-queue DoS (unbounded queue jams withdrawals)](patterns/30-staking-exit-queue-dos.md) | Medium to High |
| 35 | [Staking reward dilution via late joiner (reward-per-share computed before deposit)](patterns/35-staking-reward-dilution.md) | Medium to High |
| 66 | [Staking reward index not settled on transfer (rewards follow the wrong holder)](patterns/66-staking-reward-index-transfer.md) | Medium to High |
| 68 | [Vesting revocation race (claim and revoke settle on different snapshots)](patterns/68-vesting-revocation-race.md) | Medium to High |
| 78 | [Staking slashing index lag (withdrawals priced before the slash lands)](patterns/78-staking-slashing-index-lag.md) | High |
| 80 | [Restaking withdrawal queue (queued exit still slashable, or slash evaded by queueing)](patterns/80-restaking-withdrawal-queue.md) | High |

## external-calls

| ID | Pattern | Typical severity |
|---|---|---|
| 37 | [Unchecked low-level call return value (failed transfer recorded as paid)](patterns/37-unchecked-low-level-call.md) | High to Critical |
| 40 | [Delegatecall to a user-controlled address (attacker code in your storage)](patterns/40-delegatecall-user-controlled.md) | Critical |

## token-standards

| ID | Pattern | Typical severity |
|---|---|---|
| 38 | [ERC-20 approve race condition (allowance change front-run)](patterns/38-erc20-approve-race.md) | Medium to High |
| 43 | [Unchecked ERC-20 transfer return value (missing SafeERC20)](patterns/43-unchecked-erc20-transfer-return.md) | High to Critical |
| 48 | [Unchecked token-hook / callback return (failed hook recorded as success)](patterns/48-unchecked-token-hook-return.md) | High |
| 51 | [Allowance not decremented on transferFrom (one approval, infinite spend)](patterns/51-allowance-not-decremented.md) | Critical |
| 64 | [Rebasing token balance assumption (shares priced on a moving balance)](patterns/64-rebasing-token-balance-assumption.md) | High to Critical |

## time-and-randomness

| ID | Pattern | Typical severity |
|---|---|---|
| 44 | [Block.timestamp dependence (miner-manipulable time)](patterns/44-block-timestamp-dependence.md) | Medium to High |

## denial-of-service

| ID | Pattern | Typical severity |
|---|---|---|
| 39 | [Unbounded-loop gas griefing DoS (array growth bricks the function)](patterns/39-unbounded-loop-dos.md) | Medium to High |

## How to use this index in an audit

1. Identify the target's classes (vault? lending? staking? distributor?).
2. Run each pattern's Detection greps for those classes.
3. For every hit, write the hypothesis, then run the
   [pre-audit checklist](checklists/PRE-AUDIT-CHECKLIST.md): mitigation
   hunt, PoC, duplicate check, score.
4. No PoC with numbers = no finding. Pattern matches alone prove nothing.
