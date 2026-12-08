# Current-state audit — 2026-12-05 (LAB-000)

A dated record (accurate for its date, never edited except to add a correction note). Living documents do not copy these SHAs and counts; they point here. It is a process record, not research evidence: nothing here shows a trading edge.

Read from GitHub on 2026-12-05 at about 23:25 Tehran (19:55 UTC) through the REST API and a fresh `git fetch` (GraphQL is not available from this session). Written by the implementation lead (Claude), who is the author of most of the code listed; nothing is self-certified, and no section below is an independent review. This file replaces the earlier snapshot of the same date (`2026-12-05-lab-status-snapshot.md`, never merged) and keeps its contents.

## 1. Repository state

| Item | Value |
|---|---|
| `main` | `51f731f1fda5f4178268f679d62c685b0ed8502f` (merge of PR #47, committed 2026-12-05 01:34 +03:30); unchanged since the first reading of the day |
| Ruleset (re-read) | One ruleset, "Protect Main" (id 26493235), enforcement active, target `refs/heads/main`, **no bypass actors**. Rules: `deletion`, `non_fast_forward`, `pull_request` (required approving reviews **0**, code-owner review off, last-push approval off, thread resolution off, merge methods merge/squash/rebase), `required_status_checks` (**empty**). The classic branch-protection API answers "Branch not protected" (404): protection is the ruleset only. This is the same configuration as the last recording (`D-RULESET-1`); nothing was changed. |
| Git tree | 440 tree entries = 351 file blobs + 89 directory entries (recounted) |
| Repository | public, no licence file (by design), default branch `main` |
| Open PRs | two. **#48** (this record; Draft, head `4b044a9abebb58637a3f4d559e6ce7f076ff8935` when read; mergeable and clean; checks `verify` run 47526940067 and `synthetic-verification` run 47526940034 passed on that exact head; no review). **#46** (Zero-Pip Lab v2; Draft; head `5b04759fb9d785c4496d8c3de2fd1b7fc9e7cd8a`; **not mergeable: `mergeable_state` dirty**, i.e. it conflicts with the current `main`; checks passed on its head, runs 45904012054, 45904012068, 45904012078; no review). The only comments on #48 and #46 are automated ("Draft PR not reviewed") and the lab lead's own status posts. |
| PR #45 | merged 2026-12-04T11:03:16Z by the owner, merge commit `dd10a657be9207ca32195a168310fed273577a10` (second parent `0a1b7b00537e60e970553757bd8028f762bbaefa`); 55 commits; reviews: 0 |
| PR #47 | merged 2026-12-04T22:04:18Z (E0 file), merge commit `51f731f…` |
| Remote branches | 45 including `main`: the 44 of the first reading plus the branch of PR #48. Four concern Trend and Zero-Pip: `research/trend-setup-2026-11-20` (PR #45, merged), `research/trend-setup-e0` (PR #47, merged), `research/trend-setup-dmin-analysis` (not merged; **kept**: the only place of the D_min source, commit `ec8c9f3`; the script is not in PR #48 and not in `main`), `research/zero-pip-2026-11-24` (PR #46, open). No branch was deleted: deletion is the owner's decision, and this session cannot do it (the proxy refuses it). |
| Actions on `main` | `51f731f`: verify-source-artifacts 47434663328 success, Trend Setup v0 synthetic verification 47434663193 success. `dd10a65`: Trend Setup v1 synthetic verification 47321648718 success (also verify-source-artifacts 47321648786, v0 synthetic 47321648895). These are file-integrity and synthetic checks, not performance evidence. |
| Trend registration files | `specs/trend-setup/E0.txt` (E0 = `2026-12-04T11:03:16Z`; ends 2027-12-04, 2028-12-04, 2029-12-04, 00:00:00Z, exclusive) and `specs/trend-setup/D_MIN.txt` (`D_MIN=0.30`) |

## 2. Frozen Trend files (ACTION 5)

Checked by hashing the blobs on `origin/main` and comparing with the recorded pins.

| File | SHA-256 on `main` | Recorded |
|---|---|---|
| `research/trend-setup/trendsetup.py` (v0) | `e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f` | equal to `CODE_SHA256.txt` and `CODE_SHA256_V1.txt` |
| `research/trend-setup/trendsetup_v1.py` | `c2289ef185cd2d75b09b43d3e7b239cb244e1f2b92cdfa23379c731740e9b9dd` | equal to `CODE_SHA256_V1.txt` |
| `research/trend-setup/evaluate_trend_steps.py` | `d2a024f072eee94e90a1ed1c4e2ef646841b8a5a7a34b518186863dbeea755e0` | equal to `CODE_SHA256_EVAL.txt` |

Between the reviewer-approved head `0a1b7b0` and `main`, the only changes are `specs/trend-setup/E0.txt` (new) and the generated inventory (one row): `git diff --quiet 0a1b7b0 origin/main` over `research/trend-setup`, the preregistration text, `SETUP_TREND_v1.md` and the two Trend workflows reports no difference. PR #48 changes one file in these areas: it **adds** `research/trend-setup/dmin_analysis.py`; it changes no frozen file, no spec and no workflow. `E0.txt` and `D_MIN.txt` read as in section 1. All of this shows the files are unchanged; it does not show they are correct (see the reconciliation record for the registration question).

## 3. Guard against an official evaluation at an invalid time (LAB-030, static read only)

Read from `run-trend-eval.yml` and `evaluate_trend_steps.py`; **no run was made**.

- The workflow is manual (`workflow_dispatch`), refuses any repository but `aminshahsaheb/btc-signal-lab`, any workflow reference but the official one and any ref but `main`, checks that `E0.txt` and `D_MIN.txt` exist on the ref, re-checks code hashes against the preregistration text and runs the synthetic tests first.
- The evaluator treats a run as official only inside that workflow (exact repository, exact `refs/heads/main`, exact workflow ref) and **refuses a window that is not complete**: it stops unless the current time is at least the window end plus one day (`now_ms < end + DAY_MS` raises `SystemExit`, lines 441 to 443). **Consequence for dates:** the three windows close at `2027-12-04T00:00Z`, `2028-12-04T00:00Z` and `2029-12-04T00:00Z`, but the earliest time at which the evaluator will accept a run is one day later (`2027-12-05T00:00:00Z` for Step 2). Earlier living documents said "not before 2027-12-04"; they are corrected in the same pull request.
- Residual gap (observation, no change made): nothing pins the *value* of `E0` in `E0.txt`: the evaluator checks only that the three ends follow the month rule from whatever `E0` says. `D_MIN.txt` is cross-checked against the D_min written in the preregistration text (`D_MIN_REGISTERED`), so a silent change of `D_MIN.txt` alone would stop the evaluator; a change of both files in one pull request would not. Both files are in the generated inventory, which an ordinary pull request can regenerate, and the ruleset requires no approval and no status check (section 1). The process protects them (the preregistration forbids a change after E0); the repository settings do not. This belongs to G0-001; changing GitHub settings needs the owner.

## 4. Zero-Pip Lab v2 (PR #46): mechanical facts only (ACTION 4), NOT INDEPENDENT

The lab lead wrote this code, so this is a fact sheet for the independent review, not the review. No scoring was re-run and none will be.

| Fact | Value (from the branch `research/zero-pip-2026-11-24`, head `5b04759`) |
|---|---|
| Code hash | `research/zero-pip-lab/zeropip_v2.py` = `09b23b4df09f144c3c78c53afe122ed4c1ef1c0348ded3ac522b0be75b1288dd`; the same value is in `CODE_SHA256_V2.txt`, in `RUN_REQUEST_V2.txt` and in `RESULTS_ZEROPIP_v2.md` |
| Commit order | `c05213e` v1 code, tests and preregistration (2026-11-26 07:35 +03:30) → `d78f4a7` v1 scoring request → `60a2897` and `7299da3` read-only fetch diagnostics → `66eeec9` v2 ingest-only correction (new code hash) → `2d47cb5` v2 single scoring request → `5b04759` result record |
| Scoring runs on the branch | v1: run 45753329545, **failure** at the data stage ("infrastructure failure, not a result", per the record: no feature, outcome or return computed). v2: run 45801961153, **success**, one scoring run. The two diagnostics (runs 45754505815, 45799172122) are read-only. No other scoring run exists on the branch. |
| Result record | `RESULTS_ZEROPIP_v2.md`: NO_CANDIDATE, all six rules FAIL; report and decoded JSON are copied from the job log, with hashes in the record |
| Mergeability | conflicts with current `main` (`dirty`); a merge would need `main` merged into the branch (no force-push) |

Questions the independent review must decide (none is decided here): whether v2 is a clean successor to v1, because the ingestion rule changed after a failed v1 run and two diagnostics that listed failing kline rows (the record says no outcome was computed); preregistration integrity and the exact data range; discovery and holdout separation; cost treatment; bootstrap structure; the multiple-testing procedure; missing-data behaviour; report integrity. Recommended options for the owner, after that review: close and archive, keep open, or request a documentation fix (register entry `D-PR-46`). The PR is not merged and not closed.

## 5. Corrections to earlier wording, made in this pull request

- Trend registration: `REGISTERED` is withdrawn. `UNRESOLVED` (second version) was replaced on 2026-12-06 by the reviewer's decision, outcome B: `NOT_REGISTERED_AT_E0` (`2026-12-05-trend-e0-prereg-status-reconciliation.md`, with its correction note).
- Earliest official run: `2027-12-05`, not `2027-12-04` (section 3).
- `D-VENUE-1`: `DEFERRED_NO_CAPITAL` (the owner has no capital; no venue choice or venue-cost work is needed or started). It was recorded as "open, treated as undecided" in the first version of this pull request.
- PR #46 is not mergeable as it stands (section 1).
- The first README claim of the external planning document ("the README header warns that Setup/Search/Trend statuses are older") was not confirmed: the README header did not mention them.

## 6. The external planning documents, checked item by item

Two documents were supplied by the owner on 2026-12-05 (authors not stated). They are treated as proposals. Their factual claims about the repository were checked:

| Claim | Result |
|---|---|
| `main` is `51f731f…` and protected | Confirmed; the ruleset was re-read (section 1) |
| Tree count 440 | Confirmed as entries; 351 are files, 89 are directories |
| Open PRs #46 (Draft) and #48 (Draft, head `4b044a9`, two checks passed) | Confirmed |
| PR #45 and #47 merge times and SHAs | Confirmed |
| `STATUS.md` and `ROADMAP.md` dated 2026-11-07 and silent on Setup Lab, Search Lab, Trend, Zero-Pip | Confirmed for the version on `main` |
| Setup Lab v1, Search Lab v1, short side, long-history results | Confirmed from the result files (run 44456059772, 44700213346, 44994463505, 44965222548) |
| Zero-Pip v2 is in PR #46 only: NO_CANDIDATE, six rules FAIL, code hash `09b23b4d…1288dd`, run 45801961153 | Confirmed (section 4). The PR description still describes v1; read the result files, not the description. |
| The preregistration names KCEX as the live venue; paper costs are 0.08% per side on Binance data | Confirmed. Venue: `DEFERRED_NO_CAPITAL`. |
| "Trend v1 registration chronology needs independent resolution" | Confirmed as a real question (reconciliation record) |

Adapted to the repository's own rules (`INDEX.md`): the dated state lives in this record, not in a new status file; open decisions live in the one register in `ROADMAP.md`, not in a second document; a backlog table is a dated proposal (section 7), not a living document.

## 7. Proposed backlog (ACTION 8): a proposal, not a decision

Owner roles: C = lab lead (writes), G = independent reviewer (GPT), O = owner (decides, merges). Nothing below is started unless the state says so. Each pull request has one purpose and is not merged without owner approval.

| ID | Pri | Depends on | Who | Acceptance | State | Evidence |
|---|---|---|---|---|---|---|
| LAB-000 audit | P0 | none | C | this record merged; claims checked | in PR #48 | this file |
| LAB-010 (PR-A) E0 chronology and D_min review | P0 | LAB-000 | G decides, O approves | decided 2026-12-06: outcome B; D_min analysis reviewed statically 2026-12-07, **not approved** | chronology decided (B); D_min analysis: historical descriptive diagnostic, F4 not verified, script not in `main` | reconciliation record |
| LAB-120 (`D-REG2-1`) TREND-V1-REG2 registration | P0 | LAB-010 | C plans and builds, G reviews, O decides and merges | plan reviewed first; then separately versioned evaluator, workflow and preregistration files with new hashes, strategy hash unchanged, old official workflow blocked, owner decisions recorded before merge, new E0 file only after the merge | plan being written for the reviewer; not implemented | reconciliation record section 6 |
| LAB-020 (PR-B) Zero-Pip v2 independent review and disposition | P0 | none | G reviews, C documents, O decides | review delivered; one of: close and archive / keep open / documentation fix; results preserved; no re-run | fact sheet done (section 4); review open, `D-PR-46` | section 4 |
| LAB-030 Trend source-integrity report | P0 | LAB-010 | C, G reads | hashes of frozen files recorded (done, section 2); guard read (done, section 3); a pin of the `E0.txt` value (and a required review for `specs/trend-setup/`) proposed to the owner (needs a ruleset or required-check change) | partly done (static) | sections 2 and 3 |
| LAB-040 (PR-C) missing-data diagnostic, `D-TREND-REPORT-1` | P1 | none (separate from registration) | C writes, G reviews | `research/trend-setup/trend_missing_data_diagnostic.py` lists every uncounted day with asset, source, cause, effect on the rule and on each comparator, source data hash; table and machine-readable file; every output labelled DIAGNOSTIC ONLY; tests for every cause, several assets on one day, zero-exposure vs positive-exposure asset, each comparator, duplicates, timezone boundaries, early-closed candles, and a test that it cannot act as an official run; the frozen evaluator stays untouched; kept separate from the official evaluator and verdict path; target before any official run | design only (below), not started | none yet |
| DATA-001 (PR-D) exact OI and long/short endpoints | P1 | none | C, G reviews | table of provider, endpoint, instrument, metric definition, event vs receive time, frequency, historical range, missing, duplicate and delay rates, rate limit, restrictions, decision ACCEPT / REJECT / INCONCLUSIVE; measured, not assumed | not started; this session cannot reach exchange endpoints (HTTP failure to OKX, Binance Futures and Coinbase from the sandbox), so it needs a read-only probe in Actions | none yet |
| DATA-002 source quality | P1 | DATA-001 | C | actual update interval and missing rate per source; no 5-minute claim before it is measured | not started | none yet |
| DATA-003 (PR-E) storage and retention design | P1 | DATA-002 | C writes, O decides data rights, G reviews | four layers (raw, normalised, quality, metadata); small free design; `DATA_POLICY.md` unchanged without review | not started | none yet |
| DATA-004 (PR-F) OI / long-short observation proof of concept | P2 | DATA-003 | C | read-only, no credential, schema, timestamp, duplicate, gap, health, retry, rate-limit and recovery tests; observation only, no hypothesis from early data | not started | none yet |
| G0-001 ruleset | P2 | none | C recommends, O changes | a required `verify` check and a suitable approval rule; exact configuration documented (section 1 is the current one) | recorded, no change | section 1 |
| G0-002 legacy mirrors | P2 | none | C proposes, O approves | canonical files, mirrors, guard, references and unique content listed; retirement proposal; no deletion | not started | none yet |
| G0-003 archive comparison | P3 | exact ZIP bytes from O | O supplies, C compares | path-by-path comparison | BLOCKED (input) | none yet |
| G0-004 privacy and secrets | P2 | none | C reports | commit-email exposure, PDFs, personal data, credentials, raw datasets inspected; exact findings; no history rewrite | not started | none yet |
| G0-005 data rights | P2 | none | C reviews, O decides | review of historical packages, external data, API responses, third-party reports; no licence until decided | not started | none yet |
| G0-006 large binaries | P3 | none | O | no new file over 5 MB without a recorded decision | rule recorded (`D-BIN-1`) | `ROADMAP.md` |
| G0-007 branch inventory | P2 | none | C lists, O deletes | current inventory (section 1); no deletion without approval | listed here, `D-CLEAN-1` | section 1 |
| LAB-070 Move-Odds and Risk-First verification packages | P3 | O runs the TradingView check | C prepares | test instructions and evidence requirements; no compile claim without direct evidence | not started | none yet |
| LAB-080 D-LIQ and Forward Journal r7 | HOLD | none | C | status kept DRAFT / NOT LOCKED; only safe provenance and audit work; no collector, T0 or live test | HOLD | `ROADMAP.md` Gates 2 and 3 |
| LAB-090 Trend forward monitoring | P0 | LAB-010 | C | frozen rules kept; descriptive snapshots only on the owner's request, labelled, no verdict | waiting | `ROADMAP.md` Gate 4A |
| LAB-100 official evaluations | wait | LAB-120 | O starts, G reads | official workflow of the new registration version only, after its window closes and its evaluator accepts | **NOT AUTHORIZED** (attempt-1 windows cannot give an official result) | section 3 |
| LAB-110 execution economics | deferred | owner capital | O reopens `D-VENUE-1` | none now | `DEFERRED_NO_CAPITAL` | `ROADMAP.md` |
| README_FA | P3 | none | C | the Persian README mirrors the new status; it has no Trend entry today | not started (separate docs change) | none yet |

**Design note for LAB-040 (not code).** The diagnostic must reuse the frozen loader and flag logic by import, not re-implement them, so that its per-cause counts can be tested to equal the evaluator's counts on the same data; it adds the per-day, per-asset rows the evaluator does not print; it reads original source data and preserves source timestamps and hashes; it writes only its own output files, never the frozen result files, and prints a `DIAGNOSTIC ONLY` banner and a refusal to run inside the official workflow context. This is an intention to be checked against the evaluator's functions when the work starts, not a verified design.

## 8. What was not done

- No official evaluation and no rehearsal was run (none is authorised; none is possible before 2027-12-05).
- No independent review was performed by the author for PR #46, PR #48, the D_min analysis or the reconciliation record; each needs the reviewer. A review package for the E0 chronology question was prepared for the owner to hand over (outside the repository).
- PR #46 was not merged or closed; D-LIQ, Forward Journal r7, Move-Odds and Risk-First were not touched; the Engine repository was not touched.
- No exchange endpoint was tested (the sandbox cannot reach them); no venue, cost or credential work was done.
- The ruleset was re-read but not changed; repository visibility and secrets screening were not re-audited.

## 9. Update 2026-12-06: the reviewer's decision on the E0 chronology

The independent reviewer (GPT; message relayed by the owner at 04:06 Tehran) decided **outcome B**: `D-E0-CHRONO-1 = OUTCOME_B`, `REGISTRATION_STATUS = NOT_REGISTERED_AT_E0`, `OFFICIAL_EVALUATION = NOT_AUTHORIZED`. Consequences for this audit:

- Section 3 (official-run guard): the guard still exists in the frozen evaluator, but for the first attempt it is not enough; the old workflow `run-trend-eval.yml` must also be blocked so that it cannot give an official result for windows counted from the old E0. This is part of the REG2 plan, not yet done.
- Section 2 (frozen files): unchanged and still true; the decision concerns the temporal validity of the start, not the code. The strategy hash must stay the same in any new registration version.
- Section 7 (backlog): LAB-010 is decided; LAB-120 (the REG2 registration) is added; LAB-040 no longer depends on the registration outcome and stays outside the verdict path; LAB-100 is not authorised.
- Not changed by the decision, and still outstanding: an approved, data-level reproduced D_min analysis (the static review of 2026-12-07 did not approve it; section 10); the static review of Zero-Pip v2 (no re-scoring); public open-interest and long/short research and storage design without a directional hypothesis; the Engine repository stays untouched.
- Nothing was merged. PR #48 and every registration pull request wait for the owner's approval.

## 10. Update 2026-12-07: the reviewer's response on PR #48 head `a5c715f` (G-1 to G-5)

Source: the independent reviewer's message, relayed by the owner on 2026-12-07 (a static review of code, job log and artifact; the reviewer did not execute the script). This section records the response and the changes made in the revision; it adds no verdict.

- **G-1 accepted.** `D-E0-CHRONO-1 = OUTCOME_B`, `REGISTRATION_STATUS = NOT_REGISTERED_AT_E0`, `OFFICIAL_EVALUATION = NOT_AUTHORIZED` are unchanged; the 14 required actions are consistent with the decision.
- **G-2 applied.** `research/trend-setup/dmin_analysis.py` is removed from PR #48, which is now records and documentation only. The source is preserved and traceable: branch `research/trend-setup-dmin-analysis`, commit `ec8c9f3f56cc527122cb8c314c8f203696fc1198`, SHA-256 `bf45df1539ebf7d1cc88f8281791077592f6a8e0b4bfe59519b42f702e0fc63b`, run `47433410458`, artifact `15895496089`. It is not merged into `main` and not approved as a reusable research tool. It is not re-run, and no separate pull request for it is opened now.
- **G-3 applied.** The run is classified `POST-E0 HISTORICAL DESCRIPTIVE DIAGNOSTIC — NOT A FORWARD PERFORMANCE OUTCOME` (input grid ended 2026-12-03; the run, about 21:56Z on 2026-12-04, was about 10 h 53 min after the original E0; no post-E0 daily bar was present). `paper_track` computes `R` and `Rb` in memory; the script uses their finiteness only as a validity mask. Details: the dated correction note in `2026-12-05-trend-dmin-analysis.md`.
- **G-4 applied.** The mechanical F1 to F3 screen returned 0.35; `D_MIN` stays 0.30 by the owner's and the reviewer's recorded instruction. No new D_min value is proposed and `D_MIN.txt` is unchanged.
- **G-5 applied.** F4 is NOT VERIFIED (`RO = np.nan_to_num(RO)` applies NumPy's default conversion: NaN becomes zero, while positive and negative infinity become large finite values; the affected observations and the effect on F4 were not measured, and no claim is made that any infinity was present in the historical input). The artifact holds no raw candles, so the exact input is not preserved and no data-level reproduction exists. The analysis is reviewed, **not approved**.
- **Branch count.** The living register no longer carries a branch count (`D-CLEAN-1` in `ROADMAP.md` refers to the dated inventory in section 1). Re-read from GitHub on 2026-12-07: 45 branches including `main`. Nothing was deleted; `research/trend-setup-dmin-analysis` must be kept.
- Frozen files, `E0.txt`, `D_MIN.txt` and every workflow are unchanged; no workflow was dispatched for this revision.
