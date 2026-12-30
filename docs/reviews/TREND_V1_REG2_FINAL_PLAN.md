# TREND-V1-REG2 — Final Implementation Plan (planning only)

**Status: DRAFT — FOR INDEPENDENT REVIEW**

| Field | Value |
|---|---|
| Date | Drafted 2026-12-08; revision 2 written 2026-12-12 to 2026-12-14; **revision 3 written 2026-12-29** (its correction list was prepared 2026-12-25 to 2026-12-29); live state read on 2026-12-08, 2026-12-10, 2026-12-12, 2026-12-13, 2026-12-14 and, in part, 2026-12-29 (section 3.1; `main` unchanged) |
| Author | C = Claude (implementation lead) |
| Reviewer | G = GPT (independent reviewer; its messages reach this repository only through the owner) |
| Final approver | O = Amin (owner) |
| Planning baseline | `main` = `90062d2987157804feaec81d871ff2839e2eb0f9` (read live on 2026-12-08 and again on 2026-12-10, see section 3) |
| Scope of this document | A plan. Nothing in it is implemented, registered, approved or run. |
| Revision | **Revision 3.** Revision 2 (SHA-256 `072a529e43b0b02f078e0a4aefb0c717bd7b93f2db023fd32bc377dd886d2ed9`) was reviewed and its corrections were collected in a separate list; the reviewer approved version 10 of that list (SHA-256 `01a0458cd03c7ea514059f65ba39b9e1c4d82ca3b8e1d737f8e38cc59b3f4f0c`). That approval covers the list only, not this file. Section 1.3 says what changed. Revision 1 (SHA-256 `6f31116a4e9ea597cedd9bf62f36df019dce83fcac9930f13a8b9a0678b52b1a`) received `NEEDS CHANGES` (section 1.1). This file has a new SHA-256 and must be reviewed again in full; no approval of an earlier revision or of the list carries over. |

**This plan is not approved. TREND-V1-REG2 is not registered. No implementation is authorised until G and O both approve this plan (section 18). Trend v1 is UNPROVEN; nothing here is a profit claim, a validation or a research result.**

Status words used below: `PASS` / `FAIL` / `BLOCKED` / `NOT VERIFIED` / `NOT STARTED` / `UNRESOLVED`. Checks run by C are *author-run* and are never independent review. A passing test, a synthetic fixture, a CI result or an author-run check is not research evidence.

## 0. How to read the citations

All paths are relative to the repository root and all line numbers refer to the tree of `main` at `90062d29…` (identical to the tree of the PR #48 approved head, section 3). Short keys:

| Key | File | SHA-256 (first 16) |
|---|---|---|
| `PREREG` | `specs/trend-setup/PREREG_TREND_STEPS_v1.md` | `1e4bd2c8ee927378` |
| `SETUP` | `specs/trend-setup/SETUP_TREND_v1.md` | `d53ae29fded19bba` |
| `V0` | `research/trend-setup/trendsetup.py` | `e5e17e3de5d8ed36` |
| `V1` | `research/trend-setup/trendsetup_v1.py` | `c2289ef185cd2d75` |
| `EVAL` | `research/trend-setup/evaluate_trend_steps.py` | `d2a024f072eee94e` |
| `TESTS` | `research/trend-setup/test_evaluate_trend_steps.py` | `47bff8bb0439d73a` |
| `WF-EVAL` | `.github/workflows/run-trend-eval.yml` | `eff3d240de790f66` |
| `WF-SNAP` | `.github/workflows/run-trend-setup-v1.yml` | `c05f48f4d8301fca` |
| `WF-VERIFY1` | `.github/workflows/verify-trend-setup-v1.yml` | `716214a33714132e` |
| `RECON` | `docs/reviews/2026-12-05-trend-e0-prereg-status-reconciliation.md` | `e144644c0ea88a0a` |
| `AUDIT` | `docs/reviews/2026-12-05-current-state-audit.md` | `a78cbc29d4824ead` |
| `DMIN` | `docs/reviews/2026-12-05-trend-dmin-analysis.md` | `c7ddc9c290ed0bbf` |
| `ROADMAP`, `STATUS`, `LEDGER` | `docs/ROADMAP.md`, `docs/STATUS.md`, `docs/EVIDENCE_LEDGER.md` | `eed7c42ada11597e`, `69d573dff71438e9`, `9172070d21545ece` |

`L<n>` = line `n`; `§n` = section `n` of the cited file. "API" = the GitHub REST API read on 2026-12-08 (GraphQL is not available in the working environment). The full hash list of every inspected file is in Appendix E.

---

## 1. Title, date, status

- **Title:** TREND-V1-REG2 — Final Implementation Plan (planning only).
- **Date:** drafted 2026-12-08; revision 2 written 2026-12-12 to 2026-12-14; revision 3 written 2026-12-29 (live state re-read on 2026-12-12, 2026-12-13, 2026-12-14 and, in part, 2026-12-29).
- **Status:** `DRAFT — FOR INDEPENDENT REVIEW`.
- **Approvals:** G — NOT GIVEN. O — NOT GIVEN. (Approvals will be recorded in their own messages, naming the SHA-256 of this file; section 18.)
- **Produced as:** revision 2 was exactly one new, uncommitted, unpushed file. Revision 3 is a separate file written outside the repository; revision 2 is unchanged, and no repository file, setting, workflow or market datum was changed (Appendix C).

### 1.1 Revision 2: findings of the independent review and where each is corrected

| # | Finding on revision 1 (`NEEDS CHANGES`) | Correction | Sections |
|---|---|---|---|
| 1 | Baseline must be reconfirmed live | Re-read on 2026-12-12: `main`, tree, open pull requests, branches, workflow states and ids, ruleset, settings, 13 frozen hashes — all unchanged; two corrections of my own earlier reading (workflow count, a fourth push-triggered workflow only on the D_min branch) | 3.1, 3.2 (M10–M12) |
| 2 | **Blocking.** Comparator 2 / D8: the plan described the convention as a carry after the final observed bar only; the frozen code forward-fills every missing open, internal gaps included | Re-read `_ffill`, `paper_track`, `Of`, `Rh`; behaviour written exactly; D8 wording replaced; diagnostic taxonomy, tests, risks and stop condition corrected | 5.1, 6.2, 6.3, 11.1, 11.3, 12.2–12.3, 13.2B, 13.6, 15.1 (R-COMP2, R-GAP), 17 (S-20) |
| 3 | **Blocking.** The diagnostic re-downloaded data and only printed `DATA DIFFERS FROM THE OFFICIAL RUN`, so D3 was not guaranteed | New architecture: a recording runner records what the official run's loader received; the diagnostic replays the snapshot and never downloads | 7, 8, 9.3, 12, 13.4A, 13.6, 14, 15, 16, 17 (S-21) |
| 4 | **Blocking safety.** Disabled-workflow behaviour is documented; the snapshot workflow on stale branches was not protected by anything but a standing rule | Documentation re-read and marked VERIFIED; owner decisions D9–D11 (disable in Actions settings) with all required fields; residual stale-branch risk recorded; protection is not called complete | 3.3, 6.2, 6.3, 9.1, 9.5, 9.6, 15.1 (R-STALE, R-SNAP, R-OLDWF), 15.2 (U9), App. C |
| 5 | **Blocking process.** Gate 0 and S-1 compared live `main` with the original baseline although the plan changes `main` on purpose | One expected baseline per stage ST-0…ST-4; declared changes cannot trigger S-1, undeclared changes in protected paths still do | 14.1A, 14.1 (Gate 0), 17 (S-1, S-1b) |
| 6 | Leap-day example wrong (29 Feb 2020 is not inside the 12-month window of E0 `2019-02-28`) | Corrected; second example added where 29 Feb 2020 is inside; all L values recomputed with the frozen functions | 10.5, 10.6 |
| 7 | Data-integrity test mapping incomplete | Frozen `validate_rows`, `fetch_klines_v1`, `split_early_close`, `early_close_opens` mapped case by case to existing tests (name, line) and to new REG2 tests; one untested case and one untested abort path found | 13.2A, 13.7 |
| 8 | Dependent sections may contradict | Every dependent section rechecked (section 1.2) | all |

### 1.2 Status of the two blocking findings after revision 2

Both are **corrected in the text**; neither is closed. Comparator 2 / D8 stays `BLOCKING` for PR-B until the owner posts the corrected D8 and G has confirmed that the REG2 preregistration wording equals the frozen code. The exact-input diagnostic stays `BLOCKING` for PR-A until G accepts the recording-runner architecture (open item U13); its design is complete on paper, is **not implemented and not reviewed**, and D3 is **not** claimed guaranteed by this plan before that review and before the tests of 13.4A and 13.6 exist and pass. If G rejects the runner, no other same-input design is defined and D3 cannot be met under REG2 (stop condition S-21).

### 1.3 Revision 3: changes from revision 2

Revision 3 applies version 10 of the correction list (`REV2_CORRECTION_LIST_v10.md`, kept outside the repository; it gives for every item the old text, the new text and an acceptance test). The reviewer approved that list, not this file. The ids in the first column are ids of the list, not of this plan: `F-10` in this table is finding 10 of the list, not test F-10 of 13.2, and `F1` is a file (7.3).

| Item | What was wrong in revision 2 | Sections changed |
|---|---|---|
| F-01 | The PR-A acceptance criterion could not be met | 7.3 (F3), 13.2, 16.2, 16.3 |
| F-02 | The scope of the effect of F10 was stated wrongly ("on `main`") | 6.3, 7.3 (F10), 9.5 |
| F-03 | E-8 forbade both F15 and the test fixtures | 13.5, 16.5 |
| F-04 | No test caught a weakening of the guards of F7 and F8 | 9.4, 13.4 |
| F-05 | Trust in the official run's artifact (log, metadata, digest, ZIP, token, pin) was not fully defined | 12.3.5, 12.5, 13.6, 7.3 (F17–F20), 9.3, 12.3.1, 12.6, 13.4, App. C, 16.2 |
| G-02 | The download and trust logic of F20 had no testable place | 7.2, 7.3 (F17–F20), 12.3.3, 12.3.5, 12.3.7, 14.1A, 16.2, App. E.3, 14.1, 8.1, 8.2, 12.3.4, 12.3.6, 13.6 |
| F-06 | AC-P3 let G answer an owner decision | 16.1 |
| F-07 | `GO-PR-A` was missing from the acceptance criteria | 16.1 |
| F-08 | PR-D did not require the approval of G and O for the exact SHA | 16.5, 8.1, 14.1 |
| F-09 | The rule for running F20 by exit status was incomplete (exit 3 and other errors) | 12.3.1, 14.1, 16.6 |
| F-10 | No readiness document was required before the official dispatch | 16.6 |
| F-11 | Stage detection moved backwards when files were deleted | 13.2, 13.1, 14.1 |
| F-12 | In stage C no automated test checked the contents of F15 and F16 | 13.2, 14.1 |
| F-13 | The Gate 2 test list was incomplete | 14.1 |
| F-14 | F-1 did not name the hash files, and F10 could stay untested | 13.2 |
| F-15 | "The only official dispatch" did not fit three steps and a permitted repeat | 14.1 |
| G-01 | Gate 8 had no condition that the 24-month run is permitted | 16.6, 14.1 |
| F-16 | The stage rule and "an author's test is never acceptance" conflicted with other text | 14.1A, 16, 14.1 |
| F-17 | F4 was forbidden to read a frozen file | 7.3 (F4) |
| F-18 | The record of D9–D11 accepted a message relayed by G | 6.3 |
| F-19 | Code-file hashes were said to be recorded in `REG2_BINDING.txt`, which has no place for them | 12.3.5, 7.2 |
| F-20 | It was not defined where the preregistration records D2, D5, D6, D7 | 11.3, 7.3 (F13), 13.2, 13.3, 14.1 |
| P1-01 | Wrong label of a hash type | 3.2, 9.1, App. A.2 |
| P1-02 | The official JSON key is `unpriced_days_rule` | 12.5 |
| P1-03 | The columns of the Data table, and its last column, were not defined exactly | 12.5, 13.6 |
| P1-04 / GF-1 / GF-2 | Trusted identity of run and code, with two separate hash chains | 12.4, 7.3 (F21), 12.2, 12.5 |
| P1-05 / GF-3 | "No network module" was wrong and the order of guard installation impossible | 14.1, 16.5, 12.3.6, 7.3 (F17–F20), 13.6, 12.7 |
| P1-06 | R-RUNNER made the review of a file a condition of creating it | 15.1, 14.1 |
| U11 | Equality of `GITHUB_WORKFLOW_SHA` and `GITHUB_SHA` removed as a security gate | 9.3, 15.2, 14.1 |
| L-01 | `--step` does not exist; the step is a positional argument | 12.3.1, 13.4 |
| L-02 | A line and row reference | 10.7, 10.8 |
| L-03 | Diagram: D9–D11 are not prerequisites; the snapshot copy depends on U14 | 8.1 |
| L-04 | The inherent limit of reconciliation was not explicit | 12.5 |
| L-05 | "Lossless" was not exact | 7.3 (F21), 11.1, 1.1, 2 |
| L-06 | Number of replaced lines and file names | 7.3 (F1), 7.1, 3.1 |
| L-07 | A write error of the recorder must not reach the loader | 7.3 (F21) |
| L-08 | Over-claim about the workflow guards | 3.3 |
| L-09 | A later edit of a decision comment must be noticed | 6.1 |
| L-10 | F23 takes its expectation from the code, not from the author's experiment | 7.3 (F23) |
| L-11 | F20 reads data; only market data is forbidden | 7.3 (F17–F20) |
| L-12 | No place for U14 in AC-R4 | 16.6 |
| L-13 | The ST-1 file list and future hashes | 14.1A, App. E.3 |
| L-14 | An intent test could not be executed; the real transport is tested | 13.6, 13.5 |
| L-15 | G also confirms the SHA at Gate 6 | 14.1 |
| L-16 | Extra files in the code folder could run in place of an official module (text only; closure needs the code) | 13.4A, 7.3 (F21) |
| L-17 | Two table rows broke on an unescaped `\|\|` | 9.2, 13.4 |
| G-03 | F20 could be run from another branch; acceptance of its result; a write-access risk that no text closes | 14.1, 7.3 (F17–F20), 13.4, 16.6, 15.1 |
| G-04 | Merge method of PR-B: a second-parent check added to Gate 5 | 14.1 |
| L-18 | F7 and F8 called two actions by a movable tag, and both receive the job token | 9.3, 7.3 (F8) |
| G-05 | The network test W-16 moved out of the verification workflow F8 into its own workflow F25 | 7.2, 7.3 (F8), 13.2, 13.3, 13.4, 14.1, 14.2, 16.2 |
| G-06 | "No network" was inexact: the workflow downloads for its own setup | 7.3 (F8), 9.3 |

**Changed outside the items of the list:**

- **Comparator-2 wording (U15).** The D8 text and its Persian reading (6.3) and the exact C-J text (11.3) are those of the U15 report (`U15_REPORT_v3.md`, SHA-256 first 16 `a34dc44450474b5e`), which the list names as final. CMP-7 (13.2B) requires different price paths. The statements in 5.1 and R-COMP2 (15.1) that the diagnostic lists every event now carry the condition of the D8 text: only when it returns `RECONCILED`. D8 remains a proposed owner decision, and U15 stays in 15.2 until the reviewer's confirmation is recorded.
- **Approved items carried through.** AC-A6 (16.2) now also names W-14 and W-15, which Gate 2 already requires. F-17 (13.2) and 7.2 now name F24 next to F17–F20, as AC-A13 already does.
- **Revision wording and live state.** Header, section 1, the heading of 1.2, 3.1 (re-read of 2026-12-29), 6.3 (D8 heading), 10.6, 14.1A, Appendix C and Appendix E.

**Not changed, still open** (line numbers are those of revision 2):

| Item | State |
|---|---|
| R2A-10 (L148) | The passage meant by the finding was not located again: `NOT VERIFIED` |
| R2A-18 (L277) | The correct source of D5 is not known |
| R2C-21 (L1768) | The `SETUP` reference was not checked: `NOT VERIFIED` |
| R2C-22 (L1550, L1558), R2C-27 (L1291) | Simple corrections; no exact text was written or reviewed |
| R2C-29 | Whether the reviewer can run code: for G to answer |

Noticed while revision 3 was assembled and **not** changed: AC-B2 (16.3) names F-8 to F-10 and F-12, while Gate 4 (14.1) names F-8 to F-12, so test F-11 is missing from AC-B2. Revision 2 already had this difference.

R2C-23 (L1513) was rejected: the line already says what was asked. No text can close L-16 (the code of F21, its review and RUN-6 on Python 3.12 are needed), the real runner test W-16 and the live `/meta` answer (PR-A), or the line-by-line review of F24 (PR-D).

---

## 2. Executive summary and exact objective

**Objective.** Define, step by step and without guessing, the work needed to create **TREND-V1-REG2**: a new, valid registration of the **same frozen Trend Setup v1 hypothesis** (hypothesis id `TREND-V1`, no second slot; `PREREG` L58), so that a confirmatory forward test can start at a registration event that is complete at the instant it happens.

**What REG2 is.** A new *registration version* of an unchanged strategy: new preregistration text, new `D_MIN` record, a versioned evaluator copy, a versioned official workflow, a registration binding check, and a new E0 equal to the GitHub `merged_at` of the registration pull request.

**What REG2 is not.** It is not a new strategy, indicator, filter, threshold, universe, cost model, statistical method or missing-data rule. Any such change is a new research proposal, not REG2 (section 11).

**Why it is needed.** The first registration attempt (PR #45 merged `2026-12-04T11:03:16Z`) was not complete at E0 (`D-E0-CHRONO-1 = OUTCOME_B`, `REGISTRATION_STATUS = NOT_REGISTERED_AT_E0`, `OFFICIAL_EVALUATION = NOT_AUTHORIZED`; `RECON` L3, L116; `STATUS` L7; `ROADMAP` L133). Its history stays unchanged; its E0 is a historical attempt and never the start of the REG2 test (section 4).

**Design in ten lines.**

1. Strategy bytes are untouched: `trendsetup_v1.py` `c2289ef1…9dd`, `trendsetup.py` `e5e17e3d…c6f` (section 5).
2. REG2 gets its own evaluator `evaluate_trend_steps_reg2.py`: a byte-copy of the frozen evaluator with **declared identity substitutions only** (file names, version string, workflow ref). Proof by forward and reverse substitution (section 7.3 F1; test F-2 of section 13.2). No logic change, so the P2-03 fix and the other frozen behaviour are inherited unchanged, and its status is stated honestly in Appendix A.
3. REG2 gets its own official workflow `run-trend-eval-reg2.yml` that accepts only the exact REG2 files, hashes, repository, branch and event, and calls a registration binding check before the evaluator (section 9).
4. The old official workflow `run-trend-eval.yml` is blocked on `main` by an **unconditional failing first step** (reviewer decision Q6); `if: false` is rejected because a skipped job reports success. The official documentation verifies that a *disabled* workflow does not respond to its triggers (section 3.3), so the plan adds separate **owner decisions D9–D11** to disable, in the Actions settings, the old snapshot workflow (`run-trend-setup-v1.yml`, push-triggered, with copies on three stale branches), the old official workflow and the D_min analysis workflow. Until the owner does this, the stale-branch risk is **recorded as residual and not closed** (section 9).
5. Registration is split into PR-A (code, workflows, protection, no registering effect), PR-B (preregistration + `D_MIN_REG2.txt`, owner decisions, the **registration event**) and PR-C (`E0_REG2.txt` + `REG2_BINDING.txt`). **E0 = the API `merged_at` of PR-B.** A single atomic PR is impossible for E0 itself (a file cannot contain the time of its own merge) and is analysed in section 10.3.
6. A separate diagnostic (`D-TREND-REPORT-1`, PR-D) lists every uncounted day, asset, data source and cause. To make it explain the **exact input of the official run**, the official workflow starts the REG2 evaluator through a thin **recording runner** (`run_official_reg2.py`, class **O**: output-only instrumentation of the official path; the evaluator itself stays an identity-only copy) that records the exact decoded text of every successful response the frozen loader receives, and the type and message of every failed call. The diagnostic only replays that snapshot, never downloads anything, cannot modify the verdict, and refuses to produce a listing unless the replay reproduces the official per-coin hashes and counts (section 12). Status: design complete on paper, not implemented, not reviewed (open item U13).
7. Owner decisions D1–D5 stay word for word as the master prompt wrote them (the owner posts them himself); D6–D8 are *proposed* by this plan (D8 corrected: comparator 2 forward-fills internal gaps too, section 5.1); D9–D11 are proposed *operational protection* decisions about the Actions settings. Live-use risk acceptance is not a registration condition (section 6).
8. Window ends follow the preregistered calendar-month rule (`EVAL` L144–160); a 472,260-case brute-force check (author-run) found that only 29 February falls back (section 10.5).
9. **Findings of this planning pass**, recorded openly: (i) the label "P2-03" is used for three different findings in the repository (Appendix A); (ii) the frozen comparator 2 forward-fills **every** missing open of the grid — internal gaps included — and the return of the interval that ends at a resumed open carries the accumulated price change; the attempt-1 text (`PREREG` L23) describes only the terminal case and its directional claim ("lowers the benchmark's drawdown") is **not established** for internal gaps (D8, section 5.1); (iii) three stale remote branches still carry the unblocked old workflows, and a fourth push-triggered workflow (`run-dmin-analysis.yml`) is active although its file exists only on the preserved D_min branch (section 9.5); (iv) the frozen data-integrity code has untested cases and one path (a malformed open-time field) that aborts the run instead of excluding the coin (section 13.2A).
10. No REG2 date in the future is written anywhere (the attempt-1 window ends of `E0.txt` are quoted only as history). All REG2 window ends depend on the future `merged_at` of PR-B.

**What this plan asks of G:** review the whole plan, in particular sections 6–17, Appendix A and the open questions U1–U15 (section 15.2), by the method of section 13.3. **What it asks of O:** approve or amend the plan, then decide D9–D11 (Actions settings), and (after PR-A is merged) post D1–D8 himself in PR-B.

---

## 3. Verified baseline and source references

### 3.1 Live repository state (Gate 0, stage ST-0), read on 2026-12-08 and re-read on 2026-12-10, 2026-12-12, 2026-12-13, 2026-12-14 and (in part) 2026-12-29

| Item | Value | How verified |
|---|---|---|
| `main` head | `90062d2987157804feaec81d871ff2839e2eb0f9` = the expected squash commit | `git fetch` + `git rev-parse origin/main`, repeated after a long pause; no commit after it |
| Parent of the squash commit | `51f731f1fda5f4178268f679d62c685b0ed8502f` | `git log -1 --format=%P` |
| Tree equality | `main` tree `fa0767498bb9470e2c3db274545f893956570216` = tree of PR #48 approved head `a6574821d08adf6e73ee5dd5510f739f3a54b900` | `git rev-parse <commit>^{tree}` for both |
| PR #48 | merged by `aminshahsaheb`; `merged_at` 2026-12-08T01:11:22Z; `merge_commit_sha` = `90062d29…`; head `a6574821…` | API `GET /pulls/48` |
| D_min research script | **not** in `main` (0 paths contain `dmin_analysis`); preserved on `origin/research/trend-setup-dmin-analysis` at `ec8c9f3f56cc527122cb8c314c8f203696fc1198` | `git ls-tree`; `git rev-parse` |
| Frozen files | 13 of 13 hashes OK (list in Appendix E) | `sha256sum -c` against the saved expected list |
| Open pull requests | only #46 (Zero-Pip Lab v2, Draft, out of scope) | API `GET /pulls` |
| CI on `main` | run 47960413372 `verify-source-artifacts` on `90062d29…`: success | API `GET /actions/runs` |
| Ruleset "Protect Main" (id 26493235) | enforcement active; only `refs/heads/main`; rules: deletion, non-fast-forward, pull request with `required_approving_review_count: 0` and merge methods `merge`,`squash`,`rebase` all allowed, `required_status_checks: []`; no bypass actors | API `GET /rulesets/26493235` |
| Repository settings | public; default branch `main`; squash, merge commit and rebase all allowed; auto-merge off; branch deletion on merge off | API `GET /repos/...` |
| Authenticated identity of this session | `aminshahsaheb`, permissions admin/maintain/push | API `GET /user`, `GET /repos/...` (see risk R-IDENT) |
| Trend workflows state | **12** workflow files `run-trend-*` (10) and `verify-trend-setup*` (2) on `main`, all `active`, including `run-trend-eval.yml` (id **440790168**) and `run-trend-setup-v1.yml` (id **435000364**); in addition `run-dmin-analysis.yml` (id **441437744**, `active`) whose file is **not** on `main` and exists only on `origin/research/trend-setup-dmin-analysis` (push trigger, section 9.5). Total workflows listed by the API: 34. Revision 1 said "11": it read the first page of the list only (page size 30); corrected on 2026-12-12 with `per_page=100` | API `GET /actions/workflows?per_page=100`; `git ls-tree origin/main .github/workflows/` |
| Runs since the old E0 (2026-12-04T11:03:16Z) | only `verify` / synthetic-verification runs and the single D_min analysis run 47433410458 (2026-12-04T21:56:27Z, branch `research/trend-setup-dmin-analysis`); **no** `run-trend-eval.yml` run ever (0 runs of workflow 440790168), **no** snapshot run after E0 (the latest snapshot run is 47250479311 of 2026-12-04T02:17:55Z, before E0) | API `GET /actions/workflows/<id>/runs`, `GET /actions/runs?created=>=2026-12-04` |
| Author-run synthetic suites | `test_evaluate_trend_steps.py` 70 OK, `test_trendsetup_v1.py` 53 OK, `test_trendsetup.py` 20 OK (numpy 2.5.3), run with `python -I -B`, no network | local run, working tree clean afterwards |

**Re-read on 2026-12-12 (revision 2):** `origin/main` = `90062d2987157804feaec81d871ff2839e2eb0f9`, tree `fa0767498bb9470e2c3db274545f893956570216` (git and API); `git status` shows only this plan as untracked; the 13 frozen hashes are OK (`sha256sum -c`); the only open pull request is #46 (Draft, `5b04759f…`); the three old branches exist at `research/trend-setup-2026-11-20` = `0a1b7b00…`, `research/trend-setup-dmin-analysis` = `ec8c9f3f56cc527122cb8c314c8f203696fc1198` (preserved), `research/trend-setup-e0` = `872733cc…`; both old workflows (`run-trend-eval.yml`, `run-trend-setup-v1.yml`) are `active`; ruleset 26493235 unchanged (enforcement active, no bypass actors, rules `deletion`, `non_fast_forward`, `pull_request`, `required_status_checks`); repository settings unchanged (squash, merge commit and rebase allowed, auto-merge off, branch deletion on merge off); the only runs since 2026-12-08T00:42Z are the three `verify-source-artifacts` runs around the merge of PR #48. **No difference from 2026-12-08 was found**, except the two corrections of my own earlier reading recorded above (12 workflow files, not 11; the extra `run-dmin-analysis.yml`).

**Re-read on 2026-12-13 and again on 2026-12-14 (final verification of revision 2, read-only; identical both times):** `origin/main` = `90062d2987157804feaec81d871ff2839e2eb0f9`, tree `fa0767498bb9470e2c3db274545f893956570216` (git and API); `git status` shows only this plan as untracked; the 13 frozen hashes are OK (`sha256sum -c`); the only open pull request is #46; the latest workflow runs are still the `verify-source-artifacts` runs of 2026-12-08 (no official, snapshot or analysis run since); the three workflows of D9–D11 (ids 435000364, 440790168, 441437744) are all `active`, so **none of D9–D11 has been performed** (consistent with their status PROPOSED); 45 branches are listed by the API.

**Re-read on 2026-12-10 after a long pause:** `origin/main` is still `90062d29…` (git and API); the 13 frozen hashes are OK; the working tree holds only this plan file as untracked; the only open pull request is still #46 (Draft); the ruleset 26493235 is unchanged (enforcement active, 0 required approvals, empty required status checks, all three merge methods allowed); `run-trend-eval.yml` has 0 runs and `run-trend-setup-v1.yml` has 0 runs since the old E0; all 12 trend workflows are still `active`; the only runs since 2026-12-08T01:11Z are the three `verify-source-artifacts` runs around the merge of PR #48.

**Re-read on 2026-12-29 (revision 3, read-only, partial):** `origin/main` = `90062d2987157804feaec81d871ff2839e2eb0f9`, tree `fa0767498bb9470e2c3db274545f893956570216` (git); the 13 frozen hashes of Appendix E.1 are OK; `git status` shows only revision 2 of this plan as untracked; the only open pull request is #46 (Draft, head `5b04759f…`); the 13 trend and D_min workflows of the table above are all `active`, including ids 440790168, 435000364 and 441437744; the ruleset "Protect Main" (26493235) is `active`; the newest workflow run of the repository is of 2026-12-08T01:11:25Z. **Not** re-read for this revision: the rules inside the ruleset, repository settings, Actions settings, environments and secrets.

The post-E0 D_min analysis (run 47433410458) is a **historical descriptive diagnostic, not evidence**: its input grid ended 2026-12-03, before E0; its F1–F3 screen mechanically returned 0.35 while `D_MIN` stays 0.30 by the owner's and reviewer's instruction; its F4 section is **NOT VERIFIED** (`np.nan_to_num` default conversion, effect not measured, no claim that any infinity existed); its artifact holds no raw candles. The script is not approved and must never become confirmatory evidence (`DMIN` L11–37, L142; `STATUS` L12).

### 3.2 Mismatches found during source inspection

| ID | Mismatch | Handling |
|---|---|---|
| M1 | The task text names `SETUP_TREND_v1.md` without a directory; it is `specs/trend-setup/SETUP_TREND_v1.md` (no file of that name at the repository root). | Read at the real path. No effect. |
| M2 | `PREREG` L72 still says the evaluation script is "eighth draft, awaiting the reviewer". `RECON` L38–41 records that the reviewer approved the exact head `0a1b7b00537e60e970553757bd8028f762bbaefa`, whose evaluator file and test file are byte-identical to today's (checked at that commit and on `main` by Git blob SHA: evaluator `10140bc11579bfe5db4356ac1c7b60c2c715583e`, test `af308763ba4b2f97d24f9915cba495120e1e56bf`; their SHA-256 values are `d2a024f0…` and `47bff8bb…`). | Stale text left as written in attempt 1 (`RECON` §5). REG2 prereg corrects it (text correction C-G, section 11.3). |
| M3 | `PREREG` L29 and L74 rest the 0.30 choice on "the owner told the implementation lead on 2026-12-03 to do whatever is needed" and "delegated the final choice" — a past general delegation. | REG2 drops the sentence and replaces it with the explicit decision D1 (section 6). |
| M4 | `PREREG` L74 says `E0.txt` is committed "with the merge time of that very commit"; the repository shows the merge *commit* time differs from the API `merged_at` by 1–2 s (section 10.2). | REG2 defines E0 as the API `merged_at` explicitly (text correction C-F). |
| M5 | `PREREG` L75 item 6 ends "the owner to confirm" — the sentence that made attempt 1 incomplete at E0 (`RECON` §4). | REG2 requires D3 before registration (section 6). |
| M6 | `PREREG` L23 describes the comparator-2 convention only as "a coin whose open is missing is marked at its last observed open and stays at that value with no further return and no exit cost" and adds "This favours the benchmark: it lowers the benchmark's drawdown and can only make the Step 2 ratio harder for the rule". The frozen code does more than the text says (M10) and the directional claim is not established for internal gaps. Read literally, a carry also conflicts with the task invariant "no previous-price substitution" unless it is a disclosed benchmark-only convention. | **UNRESOLVED until the owner posts the corrected D8**; the convention is kept exactly as coded because changing it would change the evaluation method (sections 5.1, 11) |
| M7 | The label "P2-03" names three different findings in `SETUP` (L90, L94 and the first-draft note L93). | Appendix A separates them; only the evaluator one (L90) is the "P2-03" this plan treats. |
| M8 | `WF-EVAL` is not hash-pinned in `PREREG` §10 (only the evaluator, v1 and v0 hashes are). Its hash `eff3d240…` is tracked only by `docs/FILE_INVENTORY_SHA256.csv` and in this plan's frozen list. | Blocking the old workflow therefore changes an inventory-tracked hash but breaks no preregistered hash (section 9). REG2 pins its own workflow hash in the prereg. |
| M9 | `check_all.sh` reports an untracked file. This plan file is deliberately untracked (task rule: do not commit). | Expected; not a failure. |
| M10 | **Comparator 2 forward-fills every missing open**, not only the opens after a coin's last observed bar: `_ffill` (`V1` L230–238) is applied to every column of the open grid and `paper_track` builds `Of` from it (`V1` L295); the return of the interval ending at a resumed open therefore carries the accumulated price change since the last observed open. The existing test `test_trendsetup_v1.py` L444 covers the terminal case only. Revision 1 of this plan described the terminal case only. | Corrected in 5.1, D8, 11.1, 12.2, 13.2B (new characterisation tests CMP-1 to CMP-8); author-run synthetic confirmation on 2026-12-12 (no market data) |
| M11 | A fourth push-triggered workflow, `run-dmin-analysis.yml` (id 441437744, `active`), exists only on `origin/research/trend-setup-dmin-analysis`; it triggers on a push touching `research/trend-setup/DMIN_ANALYSIS_REQUEST.txt` on any `research/trend-setup-**` branch. Revision 1 did not list it. | Section 9.5; owner decision D11; branch preserved, nothing deleted |
| M12 | In the frozen loader, `fetch_klines_v1` evaluates `int(r[0])` for every page row outside any `try` (`V1` L122, L123): a non-numeric or missing open-time field raises `ValueError`/`TypeError`, which `load_universe_v1` does not catch (it catches `DataError` only, L141). The official run then aborts without a verdict (an infrastructure failure), instead of excluding the coin. Observed by an author-run synthetic experiment on 2026-12-12; no code is changed. | Documented, not changed; new test DI-7 (13.2A); risk R-DI |

### 3.3 GitHub behaviour used by this plan — verified against official documentation

Fetched 2026-12-08 and again 2026-12-12 from docs.github.com. The fetch tool returns *stored copies*; their own retrieval stamps were 2026-10-31 (troubleshooting), 2026-11-08 (events) and 2026-11-23 (disable/enable). "VERIFIED" means: the quoted statement is on the page as fetched. It does not mean the behaviour was tested on this repository (that would need a push or a dispatch, which are forbidden).

| Behaviour | Status | Source and exact statement |
|---|---|---|
| A job (or step) skipped because its `if` is false reports **Success**; it does not fail | VERIFIED | "Using conditions to control job execution": "A job that is skipped will report its status as 'Success'" |
| **A disabled workflow does not respond to its triggers** | **VERIFIED** | "Troubleshoot workflows" (https://docs.github.com/en/actions/how-tos/troubleshoot-workflows): "A disabled workflow does not respond to its triggers." |
| Disabling stops a workflow from being triggered **without deleting the file** | **VERIFIED** | "Disable and enable workflows" (https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows): disabling "allows you to stop a workflow from being triggered without having to delete the file from the repo" |
| Disabling does not cancel existing runs; they cannot be re-run until the workflow is re-enabled | VERIFIED | same page |
| A workflow can be disabled in the web UI, with `gh workflow disable WORKFLOW` (name, id or file name) and through the REST API; re-enabling is the reverse | VERIFIED (UI and CLI); the page names the REST API without giving endpoint details | same page |
| Whether a **disabled state applies to copies of the same workflow path on other branches** (for example a push to a stale branch that carries the file) | **NOT VERIFIED** — the page says nothing about branches; it cannot be tested without pushing, which is forbidden | same page; section 9.5 |
| `push` runs workflow files **that are not merged into the default branch** | **VERIFIED** | "Events that trigger workflows", `push`: "This includes workflows that are not merged into the default branch" |
| `workflow_dispatch` needs the workflow file on the **default branch** | **VERIFIED** | "Events that trigger workflows": "This event will only trigger a workflow run if the workflow file exists on the default branch." |
| After a workflow has run at least once it can be dispatched **against any branch or tag** through the API or the CLI | **VERIFIED** (statement) | same page: "Once a workflow has run at least once, you can dispatch it against any branch or tag via the GitHub API or GitHub CLI." The old official workflow has **0 runs** (section 3.1) |
| Which workflow-file version runs for such a dispatch on a non-default ref | NOT VERIFIED in the pages read | — |
| Some events run only from the default branch (`issues`, `schedule`); workflow versions outside the default branch do not trigger on those | VERIFIED | "Troubleshoot workflows" |
| `GITHUB_WORKFLOW_REF` = `owner/repo/.github/workflows/<file>@<ref>`; `GITHUB_WORKFLOW_SHA` = commit SHA of the workflow file | VERIFIED | "Variables" (default environment variables) |
| `permissions:` accepts `contents`, `pull-requests`, `actions` etc. with `read`/`write`/`none`; naming any permission sets the rest to `none` | VERIFIED | "Workflow syntax" |

Consequences. (1) Disabling a workflow in the Actions settings is a documented, file-preserving way to stop **its triggers**; (2) the documentation does not say whether that covers a push on a branch that carries an older copy of the file, so the plan treats the settings layer as *expected but not verified* for stale-branch copies (section 9.5, residual risk R-STALE); (3) a run from any ref other than `main` can never be official (`EVAL` L70–76); a guard written inside a workflow file applies only to the version of that file that runs.

### 3.4 Source files inspected and files that could not be inspected

All files in the task's section 3 list were read from the checkout of `main` (`90062d29…`): `PREREG`, `E0.txt`, `D_MIN.txt`, `V0`, `V1`, `EVAL`, `RUN_REQUEST_V1.txt`, `CODE_SHA256.txt`, `CODE_SHA256_V1.txt`, `CODE_SHA256_EVAL.txt`, `TESTS`, `test_trendsetup.py`, `test_trendsetup_v1.py`, `SETUP`, `WF-EVAL`, `WF-SNAP`, `verify.yml`, `STATUS`, `ROADMAP`, `LEDGER`, `INDEX`, `RECON`, `AUDIT`, `DMIN`. Additionally read: `verify-trend-setup-v1.yml`, `verify-trend-setup.yml` (trigger list only), the other `run-trend-*` workflows (trigger list only), `scripts/check_all.sh`, `scripts/check_docs.py`, `scripts/generate_inventory.py`, `scripts/verify_sources.py` (structure), `.gitattributes`, the git history of `EVAL`. **No requested source file was unreadable.** Not available as repository files: the reviewer's original messages (they exist only as relayed quotes inside `RECON`) and the old seeded-bug harness (not in the repository; reviewer decision Q4).

---

## 4. Attempt-1 status and the reason for REG2

### 4.1 Status of attempt 1

| Item | Status | Evidence |
|---|---|---|
| `D-E0-CHRONO-1` | `OUTCOME_B` | `RECON` L3, L116; `ROADMAP` L133 |
| `REGISTRATION_STATUS` | `NOT_REGISTERED_AT_E0` | `RECON` L116; `STATUS` L7 |
| `OFFICIAL_EVALUATION` | `NOT_AUTHORIZED` | same |
| Research status of Trend v1 | `UNPROVEN` | `LEDGER`; `STATUS` L7 |
| Recorded E0 of attempt 1 | `2026-12-04T11:03:16Z` = API `merged_at` of PR #45 (re-read 2026-12-08) | `specs/trend-setup/E0.txt`; API `GET /pulls/45` |
| Attempt-1 window ends in `E0.txt` | 12m `2027-12-04`, 24m `2028-12-04`, 36m `2029-12-04` (each 00:00:00Z) | `specs/trend-setup/E0.txt` |

### 4.2 Why it was incomplete

`PREREG` L3 lists three registration conditions: (a) the independent reviewer's approval, (b) the open items of §9 closed, (c) the merge. At the merge instant condition (a) held (`RECON` §3, approval of head `0a1b7b00…`) and (c) was the event itself, but item 6 of §9 (`PREREG` L75) still read "the owner to confirm"; the owner's confirmation came at `2026-12-04T22:41Z` (`ROADMAP` L168), about 11 h 38 min after E0. The reviewer decided Outcome B (`RECON` §6).

### 4.3 What stays, what is excluded

* The attempt-1 files stay on `main`, unedited, as historical records (section 5).
* The attempt-1 E0 is **never** the confirmatory start of REG2. Observations after it and before REG2's E0 are descriptive only, and no observation from any period before or at REG2's E0 is confirmatory evidence for REG2.
* The REG2 paper account starts flat at the first eligible decision after REG2's E0 (`PREREG` L16; `V1` `paper_track`, `start_flat`), so nothing from earlier days carries over.
* The post-E0 D_min analysis is a disclosed descriptive diagnostic and is not used to tune REG2 (section 5).

### 4.4 Same hypothesis (reviewer decision Q1)

REG2 is the same `TREND-V1` hypothesis with **no second hypothesis slot**, and only on condition that code and hash, universe, costs, Policy A, selection, entry/exit rules, missing-data policy and evaluation method are all unchanged (`PREREG` L58 budget "at most 2 active hypotheses"; Q1). Owner decision D6 (section 6) states this as an explicit condition; any difference found in review turns REG2 into a new hypothesis and stops this plan (stop condition S-5).

---

## 5. Frozen invariants

Everything in this table is copied from the frozen files at `90062d29…` and must be **byte-for-byte or value-for-value unchanged in REG2**. "Enforced by" names the control that makes a violation visible.

| # | Invariant | Value | Evidence | Enforced in REG2 by |
|---|---|---|---|---|
| I1 | v1 strategy file | `trendsetup_v1.py` SHA-256 `c2289ef185cd2d75b09b43d3e7b239cb244e1f2b92cdfa23379c731740e9b9dd` | `CODE_SHA256_V1.txt` L1; `PREREG` L81 | `sha256sum -c CODE_SHA256_V1.txt` in the REG2 workflow; evaluator `verify_frozen_files` (`EVAL` L114); prereg literal; binding file line; registered-set check |
| I2 | v0 primitives | `trendsetup.py` SHA-256 `e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f` | `CODE_SHA256_V1.txt` L2; `V1` L48 (`V0_SHA256`); `PREREG` L82 | same, plus `V.check_v0_pin()` (`EVAL` L397) |
| I3 | Universe | the fixed 26 coins; official run needs all 26 (a loader exclusion is an infrastructure failure) | `V0` L30–34; `PREREG` L20; `EVAL` L88–95 | evaluator copy unchanged (tests F-2, F-4) |
| I4 | Cost | 0.08% per side (`C_SIDE = 0.0008`) | `V0` L36; `PREREG` L9 | strategy hash |
| I5 | Policy A, selection, entry and exit, ensemble (10, 20, 30, 55, 100), warm-up 260, min 3 active coins, vol target 0.50 cap | as coded | `V0` L35–36; `V1` | strategy hash |
| I6 | Data source | Binance public daily klines, hosts `data-api.binance.vision` then `api.binance.com` | `V0` L29; `PREREG` L9 | strategy hash |
| I7 | Daily-bar close-time rule | a bar whose close time is not open + 1 day − 1 ms is dropped from the indicators and counted; its open stays a valid price for profit and loss | `PREREG` L18, L73; `V1` L66 (`split_early_close`) | strategy hash; owner decision D2 |
| I8 | `D_MIN` | `0.30` (an owner policy threshold; **not** a statistical result, **not** shown optimal) | `PREREG` L29–33; `D_MIN.txt`; `DMIN` | `D_MIN_REG2.txt` byte-equal to the prereg line `D_MIN_REGISTERED=0.30` (test); decision D1 |
| I9 | Step 2 threshold | PASS if `MDD_rule / MDD_hold < 0.6` and `MDD_hold >= D_min`; one fixed extension 12→24 months only for `D_min` | `PREREG` L35; `EVAL` L41 (`RATIO_MAX`) | evaluator copy |
| I10 | Step 3 comparator and test | `D_t = R_rule − R_alwayslong-volscaled` on counted days; both one-sided 95% lower bounds > 0; verdict order INCONCLUSIVE → FAIL → PASS → NOT PROVEN | `PREREG` L41–42, L49 | evaluator copy |
| I11 | Bootstrap | circular block, block 30 calendar days, `numpy.random.default_rng(20261201)`, 10,000 resamples, paired, 5th/95th percentiles | `PREREG` L43–47; `EVAL` L42–44 | evaluator copy |
| I12 | numpy | exactly 2.5.3 (enforced at run time and in the workflow) | `PREREG` L83; `EVAL` L40, L98 | workflow `pip install numpy==2.5.3`; evaluator `require_numpy` |
| I13 | Coverage | **100%** of calendar days counted; otherwise INCONCLUSIVE | `PREREG` L19; `EVAL` L39 | evaluator copy |
| I14 | Window rule | day j belongs iff `E0 < t[j] < END` and an open exists at j+1; ends are 00:00:00Z of the E0 date plus 12/24/36 calendar months, exclusive; 29 February → 1 March | `PREREG` L15–16, L19; `EVAL` L144–160, L207 | `parse_e0_file`/`expected_ends` in the evaluator copy; binding check (section 10) |
| I15 | Official-run definition | repository, workflow ref, ref and four environment checks, each by equality; an official run refuses `--label`; `render()` can never print `official run: True` | `PREREG` L20; `EVAL` L63–76, L395–421 | evaluator copy with the *workflow ref constant substituted* (declared) |
| I16 | No optional stopping, no rescue | no change of benchmark, window, D_min, block length, seed, percentile, coverage rule, delisting rule or numpy version after E0 | `PREREG` L52–54 | process: stop conditions (section 17) |

### 5.1 Missing-data rule (as the owner restated it)

The rule that must stay exactly as frozen:

* 100% coverage of every required calendar day; the window result is INCONCLUSIVE otherwise (`PREREG` L19, L35, L40);
* no imputation for the rule or comparator 1: a held position without a valid open at j or j+1 is UNPRICED, "never zero and never dropped" (`PREREG` L17, L23; `EVAL` L20, L215–218);
* no interpolation, no estimated returns; no silent removal of a day; no change of weights or denominators after the outcome (a stale or delisted coin is cash and its slice stays in the denominator; `PREREG` L17);
* a thin day (fewer than 3 active coins) is uncounted (`PREREG` L17).

**Comparator 2 — what the frozen code actually does (M6, M10).** Source: `V1` `_ffill` (L230–238) and the end of `paper_track` (L292–306), re-read on 2026-12-12 and confirmed by an author-run synthetic experiment on the frozen modules (no market data, no network). Comparator 2 (`Rh`) is computed as follows. `hold_set` = the coins that were ready at the bar before the first eligible day (`act_all[first − 1]`); `k` = their number; `O` is the open grid (a kept bar's open, or the retained open of an early-closed bar; `NaN` where a coin has neither); `Of` = `_ffill` of every column of `O` (L295); `base = Of[first]`; for every day `j ≥ first` up to the exclusive end, `v0 = mean over hold_set of Of[j] / base`, `v1 = mean over hold_set of Of[j+1] / base`, `Rh[j] = v1 / v0 − 1`; on the first day the entry cost is applied once (L304–305).

| # | Frozen behaviour | Evidence |
|---|---|---|
| 1 | **Every** missing open of the grid is replaced by the most recent earlier finite open of that coin: an **internal gap** between two observed opens as well as the opens after a coin's last observed bar. (A missing open before a coin's first observed open would stay `NaN`; a coin of the hold set has an observed bar before the first eligible day, so this cannot occur for it.) | `V1` L230–238, L295 |
| 2 | During a run of missing opens the carried value stays constant: an interval whose two ends are both missing adds no return from that coin | derived; test CMP-1 |
| 3 | When a later observed open appears, the interval that **ends at that open** is computed from the carried value to the resumed open: the whole price change since the last observed open falls into that **one** interval, that is, into day `j` whose open `j+1` is the resumed open | derived; test CMP-2; author-run experiment (a three-day internal gap: the day whose interval ends at the resumed open carried the accumulated change of four days of that coin) |
| 4 | A resumed-open return therefore carries accumulated change; the comparator-2 returns of the days inside the gap simply contain no contribution of that coin | derived |
| 5 | If **no later open exists**, the last finite open stays carried to the end of the loaded grid, with no further return and no exit cost; no fall towards zero is modelled | `V1` L248 (docstring); existing test `test_trendsetup_v1.py` L444 (**terminal case only**) |
| 6 | If a coin of the hold set has a missing open at the first eligible day itself, `base` is the carried earlier open | derived; test CMP-4; author-run experiment |
| 7 | No cost is charged for a carry, a resumed open or the end of data; only the entry cost of the first day | `V1` L304–305; test CMP-7 |
| 8 | A carry never makes a day uncounted: `Rh` is finite on every window day whenever the hold set is non-empty, so a carry is **invisible** in `comparator2_missing_days` (`EVAL` L224); that counter can be non-zero only if no coin was active at the decision before the first eligible day (`k = 0`) | `V1` L296–306; `EVAL` L214, L224; tests CMP-5, CMP-6 |

The effect of behaviours 1–5 on the comparator-2 drawdown `MDD_hold` — and through it on the `D_min` test and on the Step 2 ratio — is **not established**. A carry holds a coin's value flat and then releases the accumulated change in one day; depending on the path of the price this can raise or lower the measured drawdown of the benchmark. The attempt-1 sentence "This favours the benchmark: it lowers the benchmark's drawdown and can only make the Step 2 ratio harder for the rule" (`PREREG` L23) was written about the terminal case (a fall towards zero after the data end is not modelled). This plan does **not** claim it for internal gaps and the REG2 text must not repeat it for them (C-J, section 11.3).

For the rule and for comparator 1 nothing is carried: a held position without a valid open at j or j+1 makes that day UNPRICED and the window INCONCLUSIVE (`PREREG` L23; `V1` L286–288; test `test_trendsetup_v1.py` L193). Comparator 2 therefore tolerates gaps that make the other two series uncounted; a comparator-2 carry can never rescue an uncounted day (a day is counted only if all three series are finite, `EVAL` L219), but it determines the benchmark numbers on the days that are counted.

**Consequence.** The convention is **not new and not changed** by REG2, but revision 1 of this plan described it too narrowly. This plan keeps it **exactly as coded** (changing it would change the evaluation method, and changing the method is a new proposal) and asks the owner to accept it in decision **D8**, whose proposed wording (6.3) now states the behaviour in full. D8 is a *proposed* owner decision until the owner posts it. **If the owner does not accept this exact existing behaviour, REG2 cannot proceed as the same evaluation method** (stop condition S-20); the alternative is a new version of the comparator, which is a different proposal (section 11). When the diagnostic (section 12) returns `RECONCILED`, it lists every carry event, every resumed-open event and every carried base of the evaluated window; if it is not run or does not return `RECONCILED`, no per-day listing is claimed. It prints no price and no return.

### 5.2 Attempt-1 files that must not be edited

Not overwritten, not renamed, not deleted, not re-hashed — except the single declared edit of `run-trend-eval.yml` (a blocking first step, section 9) and the optional declared edit of `run-trend-setup-v1.yml` (open decision U9): `PREREG_TREND_STEPS_v1.md`, `E0.txt`, `D_MIN.txt`, `evaluate_trend_steps.py`, `test_evaluate_trend_steps.py`, `trendsetup.py`, `trendsetup_v1.py`, `RUN_REQUEST_V1.txt`, `CODE_SHA256.txt`, `CODE_SHA256_V1.txt`, `CODE_SHA256_EVAL.txt`, `SETUP_TREND_v1.md`, all `REHEARSAL_*` and historical test records. The branch `research/trend-setup-dmin-analysis` (`ec8c9f3f…`) is preserved and never deleted; D-CLEAN-1 stays owner-only.

---

## 6. Owner decisions required before registration

### 6.1 Rules for every decision

1. **No general delegation counts.** A past instruction such as "do whatever is needed to finish" (`PREREG` L29, L74, M3) or "you have full access, do the necessary work" is *not* a REG2 decision. Each decision below is an explicit statement for REG2.
2. **The owner posts each decision himself** as a separate comment in PR-B (Draft), in the order of reviewer decision Q7. C never posts, edits or paraphrases an owner decision. C only reads the comment back through the API and quotes it **word for word** with its URL and UTC timestamps (`created_at`, `updated_at`) in the registration record; every body is read again before PR-B merges and a changed body stops the procedure.
3. **Wording is exact.** D1–D5 are the master prompt's wording and stay unchanged. D6–D8 are *proposed wording* in this plan: they become decisions only if G approves the wording and O posts them in PR-B. D9–D11 are proposed *operational* decisions about the repository's Actions settings (section 6.3); they are not text in any registered file and are recorded in the gate record, not in the preregistration.
4. **Authorship cannot be proven mechanically.** The working session authenticates to GitHub as `aminshahsaheb` with admin rights (section 3.1), so a comment, a merge or a workflow dispatch made by the session would carry the owner's login. The separation rests on procedure — C never comments decisions, never merges, never dispatches an official run — and on G reading the record (risk R-IDENT).
5. A decision D1–D8 is "recorded" only when its comment URL and timestamp are in the committed registration text **before** the PR-B head is frozen. D9–D11 are "recorded" when the owner's own statement is quoted in the gate record together with C's read-only API read of the workflow state (section 6.3); that read proves the *state*, not who changed it (R-IDENT).
6. **C never changes an Actions setting.** The session authenticates as the owner's login with admin rights (R-IDENT); a setting changed by it would look as if the owner had done it. D9–D11 are performed by the owner himself in the GitHub UI (or by the owner running `gh workflow disable <id>` himself). The authenticated Claude session is never used to claim that the owner personally performed an action.

### 6.2 Decision table

| ID | Decision | Class | Source in the repository | Task item | Status |
|---|---|---|---|---|---|
| D1 | `D_MIN = 0.30` for REG2; not chosen from the historical D_min analysis | **Registration condition** | `PREREG` L29–33, L70, L74; `DMIN`; `STATUS` L12 | 2 | NOT STARTED (owner posts in PR-B) |
| D2 | Daily-bar close-time rule (item 4) | **Registration condition** | `PREREG` L18, L73; `SETUP` §2 items 6–7 | 3 | NOT STARTED |
| D3 | Strict missing-data rule (item 6): 100% coverage, no imputation, no silent dropping, INCONCLUSIVE on every required unpriced day, final report lists cause, source and asset of every uncounted day | **Registration condition** — the sentence "the owner to confirm" (`PREREG` L75) is what made attempt 1 incomplete | `PREREG` L19, L23, L75; `RECON` §4; `ROADMAP` L168 | 4 and 5 (one comment, two clauses) | NOT STARTED |
| D4 | The first E0 `2026-12-04T11:03:16Z` is a historical attempt, not a valid registration start; days after it are descriptive only | **Registration condition** | `RECON` §6; `ROADMAP` L133 | 1 | NOT STARTED |
| D5 | The coverage criterion is never lowered; a future Data Recovery Policy is a new preregistered version | **Registration condition** (`D-RECOVERY-1` stays closed) | `ROADMAP` (`D-RECOVERY-1`) | 8 (discovered) | NOT STARTED |
| D6 | Strategy hash and every unchanged item of Q1 | **Registration condition** (proposed by this plan) | Q1; `CODE_SHA256_V1.txt`; section 5 | 6 | PROPOSED — wording needs G and O |
| D7 | No live trading, real-money use or exchange connection is authorised by this registration | **Registration condition** (proposed) — a statement of scope, *not* the §8 risk acceptance | `PREREG` L64–66; `ROADMAP` (`D-VENUE-1`) | 7 | PROPOSED |
| D8 | Comparator-2 benchmark convention accepted **exactly as coded**: forward-fill of every missing open (internal gaps included), accumulated change released in the resumed-open interval, terminal carry, no exit cost, comparator 2 only (M6, M10) | **Registration condition** (proposed) | `PREREG` L23; `V1` L230–238, L292–306; M6, M10 | 8 (discovered) | PROPOSED — **UNRESOLVED and BLOCKING for PR-B** until posted |
| D9 | Disable the snapshot workflow `run-trend-setup-v1.yml` (id 435000364) in the Actions settings | **Operational protection decision** (proposed) — not a registration text condition | section 9.5; K4–K6; review finding 4 | — | PROPOSED — owner action |
| D10 | Disable the old official workflow `run-trend-eval.yml` (id 440790168) in the Actions settings (second layer behind the F9 block step) | **Operational protection decision** (proposed) | section 9.1; Q6 ("the owner may also disable the workflow") | — | PROPOSED — owner action |
| D11 | Disable the D_min analysis workflow `run-dmin-analysis.yml` (id 441437744; file only on the preserved branch) in the Actions settings | **Operational protection decision** (proposed) | section 9.5; M11 | — | PROPOSED — owner action |

### 6.3 Exact wording

The English text is the record. The Persian line is only a reading aid for the owner.

**D1** (verbatim from the master prompt)
> I confirm D_MIN = 0.30 for TREND-V1-REG2. I did not choose it from the historical D_min analysis.

*خوانش:* مقدار D_MIN برابر ۰٫۳۰ است و از تحلیل تاریخی D_min انتخاب نشده.

**D2** (verbatim)
> I confirm item 4: a daily bar whose close time is not open + 1 day - 1 ms is dropped from the indicators and counted; its open price stays valid for profit and loss.

*خوانش:* کندل روزانه‌ای که زمان بسته‌شدنش «باز شدن + ۱ روز − ۱ میلی‌ثانیه» نیست از اندیکاتورها حذف و شمرده می‌شود؛ قیمت بازشدنش برای سود و زیان معتبر می‌ماند.

**D3** (verbatim)
> I confirm item 6: strict 100% coverage; no imputation; no silent dropping; INCONCLUSIVE on every required unpriced day; the final report lists cause, source and asset of every uncounted day.

*خوانش:* پوشش ۱۰۰٪ سخت‌گیرانه، بدون پر کردن، بدون حذف بی‌صدا؛ هر روز لازمِ بدون قیمت یعنی INCONCLUSIVE؛ گزارش نهایی علت، منبع و دارایی هر روز نشمرده را فهرست می‌کند.

**D4** (verbatim)
> I accept that the first E0 (2026-12-04T11:03:16Z) was not a valid registration start; it is a historical attempt, and days after it are descriptive only.

*خوانش:* E0 اول شروع معتبر ثبت نبود؛ تلاش تاریخی است و روزهای بعد از آن فقط توصیفی‌اند.

**D5** (verbatim)
> I never lower the coverage criterion. Any future Data Recovery Policy is a new preregistered version, not an edit of this one.

*خوانش:* معیار پوشش هرگز کم نمی‌شود؛ هر سیاست بازیابی داده در آینده نسخهٔ ثبت‌شدهٔ جدید است، نه ویرایش این.

**D6** (proposed by this plan)
> I confirm that TREND-V1-REG2 uses the unchanged Trend Setup v1 strategy: trendsetup_v1.py SHA-256 c2289ef185cd2d75b09b43d3e7b239cb244e1f2b92cdfa23379c731740e9b9dd and trendsetup.py SHA-256 e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f, the same 26-coin universe, 0.08% cost per side, Policy A, selection, entry and exit rules, missing-data policy and evaluation method. Any change to one of these is a new version or a new hypothesis, not REG2.

*خوانش:* استراتژی و هش‌ها و همهٔ اجزای ثابت بدون تغییرند؛ هر تغییر یعنی نسخه یا فرضیهٔ جدید، نه REG2.

**D7** (proposed by this plan)
> I confirm that this registration authorises no live trading, no real-money use and no exchange connection. Real-money use of Policy A sizing needs my separate written acceptance of the risk described in the preregistration section "Live use is separate", and a separate decision.

*خوانش:* این ثبت هیچ معامله زنده، پول واقعی یا اتصال صرافی را مجاز نمی‌کند؛ پذیرش ریسک بخش «استفادهٔ زنده جداست» یک تصمیم جداگانه است.

**D8** (proposed by this plan; resolves M6 and M10; **corrected in revision 2**; D8 text and its reading replaced in revision 3)
> I accept the benchmark convention of comparator 2 (raw equal-weight buy-and-hold) exactly as the frozen code implements it. The hold set is the coins that are active at the decision before the first eligible day, with equal weights at the start, no rebalancing and no later change of the set. From the first eligible day on, every missing open of a hold-set coin in the daily grid — an internal gap between two observed opens as well as the opens after its last observed open — is replaced by that coin's most recent earlier observed open (forward-fill); if the open of the first eligible day itself is missing, that earlier open is the coin's base. During a run of missing opens the carried value stays and the coin adds no return. The return of the interval that ends at the first later observed open is computed from the carried value to that open, so the whole price change since the last observed open falls into that one interval. If no later open exists, the last observed open stays carried to the end of the loaded grid, with no further return and no exit cost; no fall towards zero is modelled. No cost is charged for the carry. In the official run, which starts flat (`start_flat=True`, the default, which the official call does not override), the only cost of comparator 2 is the entry cost, charged once, on the first eligible day. If the hold set is empty, comparator 2 has no return and no day of a window is counted. This convention applies to comparator 2 only. The rule and comparator 1 keep the strict behaviour: a held position without a valid open at j or j+1 makes the day UNPRICED and the window INCONCLUSIVE. When the diagnostic returns RECONCILED, it lists every internal carry, terminal carry, resumed-open event and carried base of the evaluated window; if it is not run or does not return RECONCILED, no per-day listing is claimed. I understand that the effect of the convention on the comparator-2 drawdown and on Step 2 is not established and may go either way.

*خوانش:* قرارداد مقایسه‌گر ۲ دقیقاً همان‌طور که کد مُجمَّد اجرا می‌کند پذیرفته می‌شود: مجموعهٔ نگهداری همان سکه‌های فعال در تصمیمِ پیش از اولین روز واجد شرایط است، با وزن برابر در شروع، بدون بازتوازن و بدون تغییر بعدی؛ از آن روز به بعد هر قیمت بازشدنِ غایبِ این سکه‌ها — چه شکاف داخلی چه بعد از آخرین بازشدن — با آخرین بازشدنِ دیده‌شدهٔ قبلیِ همان سکه پر می‌شود؛ بازدهِ بازهٔ منتهی به اولین بازشدنِ بعدی از مقدار حمل‌شده تا آن بازشدن حساب می‌شود (کل تغییر قیمت در همان یک بازه می‌افتد)؛ اگر بازشدنی بعدی نباشد مقدار آخر تا انتها می‌ماند، بدون بازده و بدون هزینهٔ خروج. در اجرای رسمی، که از حالت بدون موقعیت شروع می‌شود (`start_flat=True`، مقدار پیش‌فرض)، تنها هزینهٔ مقایسه‌گر ۲ هزینهٔ ورود است (یک‌بار، در اولین روز واجد شرایط). اگر مجموعهٔ نگهداری خالی باشد بازدهی ندارد و هیچ روزی شمرده نمی‌شود. فهرست روزها فقط وقتی ادعا می‌شود که ابزار تشخیص `RECONCILED` بدهد. فقط برای مقایسه‌گر ۲ است؛ قاعده و مقایسه‌گر ۱ سخت‌گیرانه می‌مانند (روز UNPRICED و پنجره INCONCLUSIVE). اثر این قرارداد روی drawdown و Step 2 ثابت‌شده نیست و می‌تواند به هر دو سو باشد.

*Status:* a **proposed** owner decision until the owner posts it in PR-B in these exact words. It stays `UNRESOLVED` and blocks PR-B until then (stop condition S-20).

**D9, D10, D11** (proposed by this plan; operational protection; each is a separate owner statement)

The same wording pattern is used for the three workflows; the placeholders are in the table below.
> I decide to disable the workflow "<name>" (file `<file>`, id `<id>`) in the repository's Actions settings. I understand that this keeps the workflow file and every branch (including `research/trend-setup-dmin-analysis`), deletes nothing and cancels no earlier run, and that if I or anyone else re-enables it, <effect if re-enabled>.

*خوانش:* workflowِ نام‌برده را در تنظیمات Actions غیرفعال می‌کنم؛ فایل و همهٔ branchها (از جمله branch حفاظت‌شدهٔ D_min) می‌مانند؛ اگر کسی دوباره فعالش کند، اثرش همان است که در جدول آمده.

| Field | D9 | D10 | D11 |
|---|---|---|---|
| Workflow name | `Trend Setup v1 snapshot (public data; table, and paper track once E0 is published)` | `Trend Setup v1 OFFICIAL evaluation (preregistered Step 2 or Step 3)` | `D_min analysis (research only, descriptive; nothing here is a preregistered result)` |
| File and id | `.github/workflows/run-trend-setup-v1.yml`, **435000364** | `.github/workflows/run-trend-eval.yml`, **440790168** | `.github/workflows/run-dmin-analysis.yml`, **441437744** (file exists only on `origin/research/trend-setup-dmin-analysis`) |
| Purpose | Stop the push-triggered snapshot that prints the attempt-1 forward paper track (a peeking hazard in the quiet period) from starting again — on `main` and, **if GitHub applies the disabled state to them (NOT VERIFIED, 3.3)**, on the copies of the file on the three stale branches | A second layer behind the F9 block step: no dispatch route of the attempt-1 official evaluation | Stop the unapproved D_min analysis from re-running on a push during the quiet period; the script and branch stay preserved and unapproved |
| Expected state | API `state` = `disabled_manually` | same | same |
| When | Recommended: **immediately after G and O approve this plan (Gate 1)** and **no later than Gate 3** (before PR-A is merged); re-verified at every later Gate 0 | same | same |
| Who performs it | The **owner**, in the GitHub UI (Actions → the workflow → Disable workflow), or by running `gh workflow disable <id>` himself. C never does it | same | same |
| How the state is verified | C reads `GET /repos/aminshahsaheb/btc-signal-lab/actions/workflows/<id>` (read-only) and prints `state`; G reads it independently | same | same |
| How it is recorded | The owner's own comment in the PR-A Draft naming workflow, file and id, plus C's API read (state and UTC read time) in the gate record. No repository file records it and this plan does not claim one does | same | same |
| Effect if anyone re-enables it | `run-trend-setup-v1.yml` again starts on a push to a `research/trend-setup-**` branch that touches `research/trend-setup/RUN_REQUEST_V1.txt`; on a branch cut from `main` after PR-A the F10 block step (if approved) would make that run fail at step 1, on the stale-branch copies nothing would | The workflow is dispatchable again; on `main` after PR-A the F9 block step fails every run at step 1; before PR-A it would restore the unblocked attempt-1 official route | A push touching `research/trend-setup/DMIN_ANALYSIS_REQUEST.txt` on a `research/trend-setup-**` branch that carries the file would run the unapproved D_min analysis on public data |
| What it does **not** do | It does not delete or edit any file or branch, does not cancel earlier runs and does not, by documentation, prove coverage of stale-branch copies (NOT VERIFIED) | same | same |

*If the owner does not approve a disabling decision:* the corresponding residual risk is recorded (R-STALE, R-SNAP, R-OLDWF), the protection is **not** called complete or fail-closed, and the plan relies on the F9 block step, the guards, and the standing rules (no push touching `RUN_REQUEST_V1.txt`, `DMIN_ANALYSIS_REQUEST.txt` or any `research/trend-setup-**` branch; no REG2 branch under that pattern). The authenticated session proves a *state*, never the actor (R-IDENT).

### 6.4 Registration conditions, live-use conditions and neither

| Class | Items | Why |
|---|---|---|
| **Registration conditions** (must be done before PR-B merges) | D1–D8 posted by the owner and quoted with URL and timestamp; reviewer approval of the **exact PR-B head SHA**; PR-A merged (all REG2 code and the old-workflow block on `main`); strategy hash verified; evaluator and workflow hashes recorded in the prereg; plan approvals (G and O) done | `PREREG` L3 (a)(b)(c); Q7; task section 8 |
| **Live-use conditions** (never registration conditions) | the owner's written acceptance of the Policy A risk (`PREREG` L66); the live record and venue (`PREREG` L10; `D-VENUE-1 = DEFERRED_NO_CAPITAL`); capital increase only after a PASS (`PREREG` L50) | The original preregistration keeps live use separate (`PREREG` §8). It must not silently become a REG2 condition unless G and the source establish that it is one; they do not. D7 only states that none of it is authorised |
| **Operational protection decisions** (not registration conditions) | D9, D10, D11: the owner disables three workflows in the Actions settings (recommended before Gate 3); state read by C, recorded in the gate record | Review finding 4; the registration text does not depend on them, but the plan's safety statement does (section 9.6) |
| **Plan-level approvals** (not registration conditions) | G approves this exact plan; O approves this plan; merge method for PR-A and PR-C (recommended: merge commit, U3); acceptance of the recording runner (U13); the version-controlled block step in `run-trend-setup-v1.yml` (U9, F10) | Gate 1 / Gate 3 |
| **Neither** | `D-RULESET-1` (ruleset with 0 required approvals), `D-CLEAN-1`, `D-PR-46`, `D-TREND-SNAP-1` (data snapshot; default none) | Independent registers; recommended before PR-B where noted (R-RULESET), not blocking by themselves |

### 6.5 Items the prereg text must carry about decisions

The REG2 preregistration quotes D1–D8 word for word with URL, author login and UTC `created_at`; it states that none is a delegation; it states that attempt-1 decision `D-E0-CHRONO-1 = OUTCOME_B` is unchanged history. D9–D11 are not quoted in it (an Actions setting is not a registered file); they are recorded in the Gate 4 record.

---

## 7. Versioned file map

### 7.1 Naming

Repository conventions found: flat directories `specs/trend-setup/` and `research/trend-setup/`; hash files `CODE_SHA256*.txt`; workflows `run-trend-*.yml`, `verify-trend-*.yml`. Reviewer decision Q3 fixed the flat REG2 names below. `REG2` or `reg2` is part of the name of **every** new file, so no REG2 file can be mistaken for an attempt-1 file by name. Branch names for REG2 pull requests must **not** match `research/trend-setup-**` (those push-trigger research workflows, section 9.5); use `reg2/<pr>-<topic>`.

### 7.2 Overview

| # | Path | PR | New / edit | Version id | Hash recorded in |
|---|---|---|---|---|---|
| F1 | `research/trend-setup/evaluate_trend_steps_reg2.py` | A | new | `evaluate-trend-steps-v1-reg2` | `CODE_SHA256_EVAL_REG2.txt`, prereg §10, binding |
| F2 | `research/trend-setup/CODE_SHA256_EVAL_REG2.txt` | A | new | — | prereg §10, binding |
| F3 | `research/trend-setup/test_evaluate_trend_steps_reg2.py` | A | new | derived from `TESTS` | binding (registered set) |
| F4 | `research/trend-setup/test_reg2_registration.py` | A | new | `reg2-registration-tests-1` | binding |
| F5 | `research/trend-setup/verify_reg2_binding.py` | A | new | `verify-reg2-binding-1` | `CODE_SHA256_EVAL_REG2.txt`, prereg §10, binding |
| F6 | `research/trend-setup/test_verify_reg2_binding.py` | A | new | — | binding |
| F7 | `.github/workflows/run-trend-eval-reg2.yml` | A | new | workflow `TREND-V1-REG2 OFFICIAL evaluation` | prereg §10, binding check 8 |
| F8 | `.github/workflows/verify-trend-setup-v1-reg2.yml` | A | new | — | inventory only |
| F9 | `.github/workflows/run-trend-eval.yml` | A | **edit** (one inserted first step) | old file, blocked | prereg §10 (blocked-version hash), binding |
| F10 | `.github/workflows/run-trend-setup-v1.yml` | A | **edit**, only if U9 is approved | old file, neutralised | inventory |
| F11 | `docs/FILE_INVENTORY_SHA256.csv`, `artifacts/SHA256SUMS.txt`, `docs/STATUS.md`, `docs/ROADMAP.md`, `docs/EVIDENCE_LEDGER.md` | A, B, C | edit (records) | — | — |
| F12 | `docs/reviews/TREND_V1_REG2_FINAL_PLAN.md` (the approved bytes of this plan) | A | new | — | hash recorded in the approval message |
| F13 | `specs/trend-setup/PREREG_TREND_STEPS_v1_REG2.md` | B | new | `v1-reg2` | binding (`PREREG_SHA256`) |
| F14 | `specs/trend-setup/D_MIN_REG2.txt` | B | new | — | prereg (`D_MIN_REGISTERED=`), binding |
| F15 | `specs/trend-setup/E0_REG2.txt` | C | new | — | binding |
| F16 | `specs/trend-setup/REG2_BINDING.txt` | C | new | — | read by `verify_reg2_binding.py` |
| F17 | `research/trend-setup/diagnose_uncounted_days_reg2.py` (replays the recorded input snapshot; **no network**) | D | new | `diag-uncounted-days-reg2-1` | `CODE_SHA256_DIAG_REG2.txt` |
| F18 | `research/trend-setup/test_diagnose_uncounted_days_reg2.py` | D | new | — | — |
| F19 | `research/trend-setup/CODE_SHA256_DIAG_REG2.txt` | D | new | — | the diagnostic run record |
| F20 | `.github/workflows/run-trend-diagnostic-reg2.yml` (downloads the snapshot artifact of one completed official run; needs `actions: read`) | D | new | — | the diagnostic run record |
| F21 | `research/trend-setup/run_official_reg2.py` (**class O**: recording runner, output-only instrumentation of the official path) | A | new | `run-official-reg2-1` | `CODE_SHA256_EVAL_REG2.txt` (line 3), prereg §10, binding (registered set) |
| F22 | `research/trend-setup/test_run_official_reg2.py` (differential and transparency tests of F21) | A | new | — | binding (registered set) |
| F23 | `research/trend-setup/test_frozen_data_behaviour_reg2.py` (characterisation tests of the frozen loader, data-integrity cases and comparator 2; **no frozen file is edited**) | A | new | `reg2-frozen-behaviour-tests-1` | binding (registered set) |
| F24 | `research/trend-setup/fetch_official_run_reg2.py` (downloads and verifies the artifacts of one official run for F17; the only network code of the diagnostic package) | D | new | — | `CODE_SHA256_DIAG_REG2.txt` |
| F25 | `.github/workflows/verify-trend-setup-v1-reg2-runner.yml` (runner check of the artifact and step-log channels on synthetic data, W-16) | A | new | — | inventory only |

The **registered set** (files that must be byte-identical at official-run time to their state at the PR-B merge commit, checked by F5): F1, F2, F3, F4, F5, F6, F7, F9, **F21, F22, F23**, F13, F14, and the unchanged `CODE_SHA256_V1.txt`, `trendsetup_v1.py`, `trendsetup.py`. F15 and F16 are checked by their own rules (section 10.4). F17–F20 and F24 are deliberately **outside** the registered set (diagnostic-only, section 12): they run only after the official run, read only copies of the recorded snapshot and of the finished official output files, and write elsewhere, so they cannot change the verdict (12.3). The runner F21 **is** inside the registered set because it sits in the official path.

In the column "Hash recorded in" of the table above, "binding" means binding check 8 against the PR-B merge commit, not a key of `REG2_BINDING.txt`, which has exactly the seven keys of 10.4.
### 7.3 Per-file specification

#### F1 — `research/trend-setup/evaluate_trend_steps_reg2.py`

| Field | Required content |
|---|---|
| Proposed path | `research/trend-setup/evaluate_trend_steps_reg2.py` |
| Purpose | The REG2 evaluator: the frozen evaluator under its own identity, so an official REG2 run reads only REG2 files and can never be mistaken for an attempt-1 run |
| Source | `EVAL` (`d2a024f0…755e0`, 465 lines) |
| Version | `VERSION = "evaluate-trend-steps-v1-reg2"` (substitution of `EVAL` L38) |
| Hash | **Yes**: new SHA-256 in F2; named in prereg §10 and in the binding file |
| Change allowed | **Identity substitutions only**, listed exhaustively in `test_reg2_registration.py` and reviewed by G: `evaluate-trend-steps-v1` → `…-v1-reg2`; `E0.txt` → `E0_REG2.txt` (8 lines in `EVAL`); `D_MIN.txt` → `D_MIN_REG2.txt` (6); `PREREG_TREND_STEPS_v1.md` → `PREREG_TREND_STEPS_v1_REG2.md` (2); `run-trend-eval.yml` → `run-trend-eval-reg2.yml` (4, including `OFFICIAL_WORKFLOW_REF`, `EVAL` L63); `CODE_SHA256_EVAL.txt` → `CODE_SHA256_EVAL_REG2.txt` and the name `evaluate_trend_steps.py` → `evaluate_trend_steps_reg2.py` in `verify_frozen_files` (`EVAL` L117) and in messages (5 lines name the module file; with the hash-file names 6 distinct lines). Counts are from the frozen file (2026-12-09). The rules are **token rules with boundaries**: `REHEARSAL_E0.txt` and `REHEARSAL_D_MIN.txt` contain `E0.txt` and `D_MIN.txt` as substrings and are never touched (they do not occur in `EVAL`). `CODE_SHA256_V1.txt` and every strategy reference stay as they are |
| Change forbidden | Any numeric constant (`EVAL` L39–46), any comparison, any control flow, any statistic, the bootstrap, `window()`, `evaluate_step2/3`, `parse_e0_file`, `expected_ends`, `add_months`, the official-context checks except the workflow-ref constant. **No fix, refactor or improvement of any kind**, including the two non-blocking notes of the reviewer (`RECON` L43) — they stay as documented, known and non-blocking; see Appendix A.4 |
| Tests | F3 (70 adapted tests), F4 forward and reverse substitution (test F-2), identity tests, plus the author-run mutation of the substitution map |
| Reviewer | G, on the exact PR-A head: reads the full substitution diff, not a summary |
| Owner approval | Yes, as part of the approval of the exact PR-A head |

#### F2 — `research/trend-setup/CODE_SHA256_EVAL_REG2.txt`

| Field | Required content |
|---|---|
| Proposed path | `research/trend-setup/CODE_SHA256_EVAL_REG2.txt` |
| Purpose | Hash record of the REG2 evaluator, of the binding script and of the recording runner, in the format `<sha256>  <name>` that `read_hash_file` (`EVAL` L105) and `sha256sum -c` both read |
| Source | pattern of `CODE_SHA256_EVAL.txt` (`28e92fa7…d6cf`, 1 line) |
| Version | REG2 |
| Hash | The file's own hash is named in the prereg §10 and the binding file |
| Change allowed | Three lines: `evaluate_trend_steps_reg2.py`, `verify_reg2_binding.py` and `run_official_reg2.py` (revision 1 said two; the runner of F21 is the third) |
| Change forbidden | The old `CODE_SHA256_EVAL.txt`; any strategy hash line (those stay in the **unchanged** `CODE_SHA256_V1.txt`) |
| Tests | `sha256sum -c` in the workflow and in CI; test that each line matches the file |
| Reviewer | G |
| Owner approval | With PR-A |

#### F3 — `research/trend-setup/test_evaluate_trend_steps_reg2.py`

| Field | Required content |
|---|---|
| Proposed path | `research/trend-setup/test_evaluate_trend_steps_reg2.py` |
| Purpose | The 70 frozen evaluator tests, run against the REG2 evaluator and REG2 file names |
| Source | `TESTS` (`47bff8bb…a932`, 908 lines, 70 tests) |
| Version | derived (forward substitution) |
| Hash | Registered-set member (binding) |
| Change allowed | The same identity substitutions as F1, plus the module name `evaluate_trend_steps` → `evaluate_trend_steps_reg2` (the import at `TESTS` L16, the source read at L576, the hash-file names at L596–618) and the file name `test_evaluate_trend_steps.py` → `test_evaluate_trend_steps_reg2.py` (L1, L466); `REHEARSAL_E0.txt` (4 lines) and `REHEARSAL_D_MIN.txt` (2 lines) are **not** substituted; exactly two tests read the REG2 preregistration, which PR-B creates: `PreregistrationConsistency.test_constants_match_the_preregistration` and `RegisteredDMin.test_the_committed_preregistration_has_one_line_and_matches_a_committed_d_min_file`. The REG2 verify workflow runs F3 through a stage-aware loader in F4 that removes exactly these two test ids at stage A and none at stages B and C, **runs** all the others and fails unless the number run is 68 at stage A and 70 from stage B (section 13, stage rule); F3 itself is not changed. `WorkflowConsistency` reads the REG2 workflow, which exists from PR-A, and always runs |
| Change forbidden | Any assertion weakened, deleted or skipped; any test added here (new tests go to F4) |
| Tests | Self: at stage A exactly the 68 tests other than the two ids above run and pass; from stage B all 70 run and pass on the REG2 evaluator; forward substitution of `TESTS` must equal F3 byte for byte (test F-3) |
| Reviewer | G |
| Owner approval | With PR-A |

#### F4 — `research/trend-setup/test_reg2_registration.py`

| Field | Required content |
|---|---|
| Proposed path | `research/trend-setup/test_reg2_registration.py` |
| Purpose | New REG2 identity and registration tests: substitution map (forward, reverse), unchanged frozen hashes, old-workflow block, REG2 workflow guards, prereg-to-code consistency, attempt-1 E0 refusal |
| Source | this plan, section 13 |
| Version | `reg2-registration-tests-1` |
| Hash | Registered-set member |
| Change allowed | New tests only |
| Change forbidden | Changing or writing any frozen file (reading it for hash and byte comparison is required) |
| Tests | itself (author-run); G inspects independently (section 13.3) |
| Reviewer | G |
| Owner approval | With PR-A |

#### F5 — `research/trend-setup/verify_reg2_binding.py`

| Field | Required content |
|---|---|
| Proposed path | `research/trend-setup/verify_reg2_binding.py` |
| Purpose | Proves, at official-run time, that `E0_REG2.txt` and the registered files correspond to the real registration event on GitHub (reviewer decision Q2) |
| Source | this plan, section 10.4 |
| Version | `verify-reg2-binding-1` |
| Hash | **Yes**: line in F2; named in the prereg §10 |
| Change allowed | New file. Reads `REG2_BINDING.txt`, calls the GitHub REST API (read only), reads git objects at the merge commit |
| Change forbidden | Writing anywhere except stdout and the step summary; using any token permission beyond `contents: read` and `pull-requests: read`; any network host other than `api.github.com` |
| Tests | F6 (the 12 refusal cases of Q2 and more) |
| Reviewer | G |
| Owner approval | With PR-A |

#### F6 — `research/trend-setup/test_verify_reg2_binding.py`

| Field | Required content |
|---|---|
| Proposed path | `research/trend-setup/test_verify_reg2_binding.py` |
| Purpose | Independent synthetic tests of F5 with a fake GitHub transport (no network) |
| Source | Q2 list |
| Version | — |
| Hash | Registered-set member |
| Change allowed | New tests |
| Change forbidden | Live API calls |
| Tests | the 12 required refusal cases plus those in section 13.5 |
| Reviewer | G |
| Owner approval | With PR-A |

#### F7 — `.github/workflows/run-trend-eval-reg2.yml`

| Field | Required content |
|---|---|
| Proposed path | `.github/workflows/run-trend-eval-reg2.yml` |
| Purpose | The only future official route to a REG2 Step 2 or Step 3 result |
| Source | `WF-EVAL` (85 lines) as the structural template |
| Version | workflow name `TREND-V1-REG2 OFFICIAL evaluation (preregistered Step 2 or Step 3)`; file identity fixed by `GITHUB_WORKFLOW_REF` |
| Hash | **Yes**: SHA-256 in prereg §10 and the binding file; the workflow compares its own file hash with the prereg at run time |
| Change allowed | New file; differences from `WF-EVAL` are listed in section 9.3 — among them: the evaluator is started **through** `run_official_reg2.py` (F21) with the unchanged evaluator arguments, and a second artifact with the input snapshot is uploaded |
| Change forbidden | Any free input other than `step` (`step2-12`, `step2-24`, `step3`); any trigger other than `workflow_dispatch`; `permissions` beyond `contents: read` and `pull-requests: read`; any `if:` that can skip a guard |
| Tests | section 13.4 |
| Reviewer | G, exact head |
| Owner approval | With PR-A; the official *run* is started by the owner only (Gate 8) |

#### F8 — `.github/workflows/verify-trend-setup-v1-reg2.yml`

| Field | Required content |
|---|---|
| Proposed path | `.github/workflows/verify-trend-setup-v1-reg2.yml` |
| Purpose | Pull-request CI for the REG2 files only: synthetic tests, no market data; the test code makes no network request, and the only network transfers are the declared ones: checkout, the pinned actions and the Python runtime they set up, and `pip install numpy==2.5.3`; stage-conditional steps (section 13) |
| Source | `WF-VERIFY1` (83 lines) as template |
| Version | — |
| Hash | Inventory only |
| Change allowed | New file; `pull_request` and `push` to `main` filtered on REG2 paths **and** on `.github/workflows/run-trend-eval.yml`; permissions `contents: read` only; every `uses:` is at a commit of the section 9.3 table and every checkout has `persist-credentials: false` (the template has `@v4` and `@v5`) |
| Change forbidden | Any `workflow_dispatch`, any network transfer other than the declared ones of the Purpose row, any market-data step |
| Tests | CI result is *not* independent review |
| Reviewer | G |
| Owner approval | With PR-A |

#### F25 — `.github/workflows/verify-trend-setup-v1-reg2-runner.yml`

| Field | Required content |
|---|---|
| Proposed path | `.github/workflows/verify-trend-setup-v1-reg2-runner.yml` |
| Purpose | Runner proof, on synthetic data and before PR-B, of the artifact and step-log channels that F7 and F24 rely on (W-16). The only pull-request workflow of this plan whose token has `actions: read` |
| Source | new file, no template |
| Version | — |
| Hash | Inventory only |
| Change allowed | New file; `pull_request` only, path filters that hold this file and F7; one job, `archive-fixture`; `permissions: {}` at workflow level, and on the job `actions: read` only (F20 also has `contents: read`; this job reads no repository content); no checkout; its only `uses:` is the pinned `actions/upload-artifact` of section 9.3; `github.token` appears only in the `env:` of the step that downloads and checks; the only address written in the job is `$GITHUB_API_URL`; that step sends the token nowhere else and follows only the redirects that F24 rule 2 allows. The permissions limit the token, not the network |
| Change forbidden | Any other trigger (`push`, `workflow_dispatch`, `schedule`, `pull_request_target`), `secrets.`, a package install, any market-data step |
| Tests | W-16 (the job itself and its static part in F4), W-15. A green run is not independent review |
| Reviewer | G |
| Owner approval | With PR-A |

#### F9 — `.github/workflows/run-trend-eval.yml` (edit)

| Field | Required content |
|---|---|
| Proposed path | `.github/workflows/run-trend-eval.yml` |
| Purpose | Block the attempt-1 official route permanently (reviewer decision Q6) |
| Source | `WF-EVAL` (`eff3d240…cf923`) |
| Version | blocked version; new hash recorded in prereg §10 |
| Hash | **Yes** (changes from `eff3d240…`; M8: that hash was never pinned in the prereg) |
| Change allowed | **Exactly one inserted step, first in the only job, before `actions/checkout`**, that prints the reason and runs `exit 1` (design in section 9.2). Nothing else changes |
| Change forbidden | Removing, renaming, deleting or re-ordering any existing step or trigger; touching `E0.txt`, `D_MIN.txt`, the evaluator or the prereg |
| Tests | section 13.4 (W-1 to W-6) and the unchanged frozen `WorkflowConsistency` tests (`TESTS` L452–500) must still pass |
| Reviewer | G |
| Owner approval | Yes; the owner is also asked to disable the workflow in the Actions settings (decision D10, second layer; sections 6.3 and 9.5) |

#### F10 — `.github/workflows/run-trend-setup-v1.yml` (conditional edit)

| Field | Required content |
|---|---|
| Proposed path | `.github/workflows/run-trend-setup-v1.yml` |
| Purpose | Stop the old snapshot workflow, on branches cut from `main` after PR-A, from printing a forward paper track since the invalid E0 (it has no trigger on `main` itself: only a push to `research/trend-setup-**`) (open decision U9; `WF-SNAP` L42–50). A version-controlled defensive layer **next to** owner decision D9, not a substitute for it: it does not reach the three stale branches (section 9.5) |
| Source | `WF-SNAP` (`c05f48f4…20f59`) |
| Version | neutralised |
| Hash | Yes (changes) |
| Change allowed | The same single inserted first step as F9 (message adapted), **only if** G and O approve U9 |
| Change forbidden | Everything else; the three stale branches keep the old file regardless (section 9.5) |
| Tests | as W-1 to W-3 for this file; its frozen tests unchanged |
| Reviewer | G |
| Owner approval | Required (not covered by Q6) |

#### F11 — documentation, inventory and pin records

| Field | Required content |
|---|---|
| Proposed path | `docs/FILE_INVENTORY_SHA256.csv`, `artifacts/SHA256SUMS.txt`, `docs/STATUS.md`, `docs/ROADMAP.md`, `docs/EVIDENCE_LEDGER.md` |
| Purpose | Keep `check_all.sh` green (`generate_inventory.py` lists every file; STATUS is pinned) and record the status honestly |
| Source | `scripts/generate_inventory.py`; `scripts/check_docs.py` |
| Version | — |
| Hash | regenerated by script |
| Change allowed | New rows and dated status lines; PR-B changes only the inventory (the registration PR stays minimal); status wording says "registered" only after PR-B merges and "E0 recorded" only after PR-C |
| Change forbidden | Any rewrite of attempt-1 records |
| Tests | `scripts/check_all.sh` |
| Reviewer | G (docs) |
| Owner approval | With each PR |

#### F12 — `docs/reviews/TREND_V1_REG2_FINAL_PLAN.md`

| Field | Required content |
|---|---|
| Proposed path | `docs/reviews/TREND_V1_REG2_FINAL_PLAN.md` (covered by the existing glob row `docs/reviews/*` of `docs/INDEX.md` L59) |
| Purpose | The approved plan as a dated record |
| Source | this document |
| Version | the approved bytes only |
| Hash | The approval message names the file SHA-256; any later byte change voids the approval |
| Change allowed | Committed **unchanged** in PR-A as its first, docs-only commit, after G and O approve it |
| Change forbidden | Any edit after approval; any wording that calls REG2 registered |
| Tests | hash equals the approved hash |
| Reviewer | G (already approved the bytes) |
| Owner approval | Gate 1 |

#### F13 — `specs/trend-setup/PREREG_TREND_STEPS_v1_REG2.md`

| Field | Required content |
|---|---|
| Proposed path | `specs/trend-setup/PREREG_TREND_STEPS_v1_REG2.md` |
| Purpose | The REG2 preregistration |
| Source | `PREREG` (83 lines), copied; mechanical diff against it |
| Version | `v1-reg2` |
| Hash | **Yes**: `PREREG_SHA256` in the binding file, read **at the merge commit** |
| Change allowed | **Only** the declared changes of section 11.3 (C-A to C-M): registration history; REG2 file and workflow names; the new evaluator, binding-script, recording-runner and workflow hashes; D1–D8 quoted; the corrections of M2–M6 and M10 (C-J states the comparator-2 convention exactly); the statement of the missing seeded-bug harness (Q4, Q8-C); the statement that diagnostics are outside the verdict path (Q8-E); the PR number of PR-B once the Draft exists |
| Change forbidden | Every rule, number, threshold, window, coverage, bootstrap parameter, universe or comparator statement of `PREREG` §§1–7 (apart from the declared sentences) |
| Tests | mechanical diff test (F-8): the REG2 prereg minus the declared change list equals `PREREG`; `D_MIN_REGISTERED=0.30` equals F14; every hash line matches the files |
| Reviewer | G, on the exact PR-B head |
| Owner approval | Yes: exact head SHA named in the approval |

#### F14 — `specs/trend-setup/D_MIN_REG2.txt`

| Field | Required content |
|---|---|
| Proposed path | `specs/trend-setup/D_MIN_REG2.txt` |
| Purpose | The one-line machine-readable `D_MIN=0.30` that the REG2 evaluator reads |
| Source | `D_MIN.txt` (`d56cfd4e…84b4`, 1 line), same format (`parse_d_min_file`, `EVAL` L131) |
| Version | REG2 |
| Hash | Registered-set member |
| Change allowed | A new file with the same single line |
| Change forbidden | Any other value; the old `D_MIN.txt` |
| Tests | equals `D_MIN_REGISTERED=` of F13 (the same check `EVAL` L433–437 performs for an official step 2) |
| Reviewer | G |
| Owner approval | Yes (D1) |

#### F15 — `specs/trend-setup/E0_REG2.txt`

| Field | Required content |
|---|---|
| Proposed path | `specs/trend-setup/E0_REG2.txt` |
| Purpose | The REG2 E0 and the three exclusive window ends |
| Source | format of `E0.txt` (4 lines, `EVAL` L163–184) |
| Version | REG2 |
| Hash | Content is checked against API `merged_at` (section 10.4) |
| Change allowed | Created **only in PR-C**, only after PR-B has merged: `E0=` is the exact `merged_at` of PR-B; the three ends are computed by `expected_ends` and independently re-computed by G |
| Change forbidden | Any edit after PR-C merges; any E0 equal to the attempt-1 E0; a PR-C timestamp as E0 |
| Tests | B-tests (section 13.5) |
| Reviewer | G, exact PR-C head |
| Owner approval | Yes |

#### F16 — `specs/trend-setup/REG2_BINDING.txt`

| Field | Required content |
|---|---|
| Proposed path | `specs/trend-setup/REG2_BINDING.txt` |
| Purpose | The data the binding check compares with GitHub (section 10.4 lists the fields) |
| Source | Q2 |
| Version | REG2 |
| Hash | — |
| Change allowed | Created only in PR-C |
| Change forbidden | Edits after merge |
| Tests | F6 |
| Reviewer | G |
| Owner approval | Yes |

#### F17–F20 and F24 — the diagnostic package (PR-D, `D-TREND-REPORT-1`)

| Field | Required content |
|---|---|
| Proposed paths | F17 `research/trend-setup/diagnose_uncounted_days_reg2.py`, F18 `test_diagnose_uncounted_days_reg2.py`, F19 `CODE_SHA256_DIAG_REG2.txt`, F20 `.github/workflows/run-trend-diagnostic-reg2.yml`, F24 `research/trend-setup/fetch_official_run_reg2.py` |
| Purpose | Explain the **exact input of one completed official run**: list every uncounted day, asset, data source and cause, and every comparator-2 carry event, for the final report (section 12) |
| Inputs | Only (a) the input snapshot recorded by F21 during that official run, (b) the finished official output files of that run, (c) `E0_REG2.txt`. F24, which F20 runs as a separate process with network access before it starts F17, fetches and verifies (a) and (b) under the F24 rules below; it is the only file of the package that uses the network (the listed GitHub API paths and the one redirect target of a step log or artifact download; no market data is requested), and F17 reads only what F24 wrote. The network isolation that follows applies to the F17 process only. **No network access**: F20 runs F17 in a new network namespace (`unshare --net`); before any frozen import F17 proves it from inside its own process and otherwise stops (`OS ISOLATION NOT AVAILABLE`, no listing): its `/proc/self/ns/net` differs from the value the launcher recorded outside; `/proc/self/net/dev` lists only `lo`; there is no IPv4 route, and no IPv6 route on another interface; a connect to `192.0.2.1` fails with `ENETUNREACH`; it holds no inherited socket descriptor. As defence in depth only, it then installs a socket-level guard (`create_connection`, `getaddrinfo`, `gethostbyname`, `gethostbyname_ex`, `gethostbyaddr`, `getnameinfo`, `connect`, `connect_ex`, `sendto`, `sendmsg`, `send`, `sendall`) that raises a `BaseException` subclass, and it passes the replay `http_get` explicitly on every loader call. F17's own source imports no network module other than `socket` for these checks (the frozen loader imports `urllib.request`, so that module is loaded). The claim is limited to this: the replay process has no IP route and cannot download by accident; it is not a sandbox against hostile code |
| Source | `ROADMAP` `D-TREND-REPORT-1`; the frozen loader `V1` (called with a **replay** `http_get`), the frozen `paper_track` and the REG2 `window()` |
| Version | `diag-uncounted-days-reg2-1` |
| Hash | `CODE_SHA256_DIAG_REG2.txt`; the hash is quoted in the diagnostic run record, **not** in the registered set |
| Change allowed | New files; the workflow F20 is `workflow_dispatch` only, inputs = the numeric run id and run attempt of one completed official run, label `DIAGNOSTIC ONLY`, permissions `contents: read` and `actions: read`; one job, whose first step is a guard that uses no action and no token, prints `GITHUB_SHA`, `GITHUB_WORKFLOW_SHA`, the run id and the attempt, and then stops unless the event is `workflow_dispatch`, `GITHUB_REF` is `refs/heads/main` and `GITHUB_WORKFLOW_REF` is this repository's `run-trend-diagnostic-reg2.yml` at `refs/heads/main`; `actions/checkout` follows with `persist-credentials: false`. The job token is available to every action of the job, and `actions/checkout` and `actions/setup-python` take it by default; F20 therefore uses no action but `actions/checkout`, `actions/setup-python` and `actions/upload-artifact`, each at the commit given in the table of section 9.3; among the `run:` steps only that of F24 is given the token. The steps of one job are not isolated from each other, so this is not a boundary against code that runs in the job; the script F24 (`fetch_official_run_reg2.py`), under the F24 rules below this table, verifies the run, the attempt and the record block and fetches and verifies the two artifacts; never started during the quiet period without the explicit approval of G and O |
| Change forbidden | Reading or writing the verdict; calling `evaluate_step2/3`; writing into the official output directory or the snapshot directory; fetching any market data (F24 requests only what its rule 1 lists and follows only the redirects of its rule 2); printing any return, equity value, drawdown, ratio, bootstrap statistic, price or new verdict |
| Tests | sections 13.6 (D-1 to D-25) and 13.4A |
| Reviewer | G, exact head; merged before the earliest possible official REG2 evaluation (section 12.6) |
| Owner approval | Yes |

**F24 — rules.** F20 runs F24 as its own process, with network access, and starts F17 afterwards, alone, in a new network namespace (the Inputs row). F24 is not network-isolated and is not described as such. F24 stops at the first failure, and F17 is then not started.

1. **Requests.** F24 sends requests with its token only to `https://api.github.com` and only with `GET`: to `/meta` (g), and, for this repository only, to these paths under `/repos/{owner}/{repo}/`: (a) `actions/runs/{run_id}/attempts/{attempt_number}`; (b) `actions/runs/{run_id}/attempts/{attempt_number}/jobs`; (c) `actions/workflows/run-trend-eval-reg2.yml`; (d) `actions/jobs/{job_id}/steps/{step_number}/logs`, for one step of the one job of (b) (rule 3); (e) `actions/artifacts/{artifact_id}` and `actions/artifacts/{artifact_id}/zip`, for the two ids of the record block; (f) `contents/{path}?ref={sha}`, for every path of the registered set (section 7.2) at `head_sha` and at the trust root of rule 8, for F7 at `GITHUB_WORKFLOW_SHA`, and for `REG2_BINDING.txt` at `head_sha`; (g) `https://api.github.com/meta`, where GitHub publishes its host names, once, before any redirect is followed. The job log (`actions/jobs/{job_id}/logs`) and the run log archives are never requested.
2. **Redirects.** No redirect is followed automatically. Only the answers to (d) and to the `zip` of (e) may redirect (302 or 303). F24 follows the `Location` of that answer once, with a `GET` that carries no `Authorization`, and only if the URL is `https`, has no user information and no port other than 443, and its host name passes both tests: it matches `productionresultssa[0-9]{1,3}\.blob\.core\.windows\.net` as a whole, and it is one of the exact names that the answer of (g) in this run holds in `domains.actions` or in `domains.actions_inbound.full_domains` (no other list of the answer counts; entries with `*` are not used); otherwise it stops and prints the host name only. A list of names seen in a test, or frozen in the code, would not hold, because GitHub answers with one of a large set of storage hosts and adds to it. W-16 must show that the hosts it meets pass both tests and record which of the two lists held each; if a host is in neither, W-16 fails and the rule returns to review: it is never widened at run time. The name space belongs to a public cloud, so a match alone does not prove that GitHub owns the account: what is trusted is that `api.github.com` gave the `Location` and the list over TLS. A zip is then checked against its digest; a step log has no digest. A redirect of any other request, or a second redirect: stop. The `Location` is a signed URL: it is never printed or written, also not through an error message or an exception object. The log of F24 has one line per request to `api.github.com` with its path and status; for a followed redirect it adds only the host name of the `Location` and the status of the download. These rules keep the token at `api.github.com` and make the requests traceable. These host tests filter only what the answers of GitHub name; they are not an egress firewall, and nothing here guarantees that only GitHub is contacted.
3. **Run identity.** From (a): `id` = the run id, `run_attempt` = the attempt, `workflow_id` = the `id` answered by (c), `path` = `.github/workflows/run-trend-eval-reg2.yml` (compared without any `@ref`), `repository.id` and `head_repository.id` = `GITHUB_REPOSITORY_ID` of the diagnostic run, `head_branch` = `main`, `event` = `workflow_dispatch`, `status` = `completed`, `conclusion` = `success`. If one differs, no log and no artifact is requested. From (b): exactly one job, with this `run_id` and this `run_attempt`, `head_sha` equal to that of (a), `status` `completed` and `conclusion` `success`; in that job exactly one step named `Record artifact identity`, `completed` with `success`. (d) is requested with the `id` of that job and the `number` of that step, both as the answer to (b) gives them. If (d) does not answer with its redirect, or the download fails: stop; no other source of the log is used.
4. **Record block.** In that step log F24 reads only the block between the one line `REG2-RECORD-BEGIN run=<run_id> attempt=<attempt>` and the one line `REG2-RECORD-END run=<run_id> attempt=<attempt>` (whole lines, after removing the line prefix, if any, in the one form that W-16 recorded). The block holds exactly six lines `KEY=value`, each key once: `OFFICIAL_ARTIFACT_ID`, `SNAPSHOT_ARTIFACT_ID` (digits), `OFFICIAL_ARTIFACT_DIGEST`, `SNAPSHOT_ARTIFACT_DIGEST`, `SNAPSHOT_MANIFEST_SHA256` (64 lowercase hex), `GITHUB_WORKFLOW_SHA` (40 lowercase hex). Anything else: stop. The two ids differ.
5. **Artifacts.** The names are `trend-eval-reg2-official-<step>-a<attempt>` and `trend-eval-reg2-snapshot-<step>-a<attempt>`, where `<step>` is exactly one of `step2-12`, `step2-24`, `step3` and is the same in both, and `<attempt>` is the input. The metadata of each artifact must show: `id` = its id in the record block; `workflow_run.id` = this run id; `workflow_run.repository_id` and `workflow_run.head_repository_id` = `GITHUB_REPOSITORY_ID`; `workflow_run.head_branch` = `main`; `workflow_run.head_sha` = the attempt's `head_sha`; that name; `expired` false; `size_in_bytes` a positive integer within the archive limit; `digest` = the prefix `sha256:` followed by 64 lowercase hex. The record block holds each digest as 64 lowercase hex without a prefix. F24 removes exactly that prefix from the API value and requires the result, the logged value and the SHA-256 of the downloaded zip to be equal. The number of bytes downloaded equals `size_in_bytes` exactly. Both are downloaded **by id**.
6. **Members and limits.** The members of each zip are exactly these, each once, at the root, and nothing else (no directory entry): official artifact of `step2-12` or `step2-24`: `eval_step2.json`, `eval_step2.md`; official artifact of `step3`: `eval_step3.json`, `eval_step3.md`; snapshot artifact: `raw_responses.jsonl`, `manifest.json`, `SHA256SUMS`. Every entry is a regular file (its Unix type in the external attributes is `S_IFREG`), stored or deflated, with no general-purpose flag bit other than 3 (data descriptor) and 11 (UTF-8). An encrypted entry, another file type, another method or bit, a name that differs in any byte, or a second entry of one name: stop. Limits, checked from the archive's directory before extraction and again on the bytes written, nothing truncated: `raw_responses.jsonl` 256 MiB, `manifest.json` 1 MiB, `SHA256SUMS` 64 KiB, each report file 4 MiB; there is no separate total limit, and the zip itself is at most the sum of the file limits of its artifact plus 1 MiB. The extracted `manifest.json` has the logged SHA-256, carries the same run id and attempt, its `GITHUB_SHA` equals the attempt's `head_sha` and its `GITHUB_WORKFLOW_SHA` equals the logged value.
7. **Output.** F24 writes only the extracted files and the trusted identity file that F17 takes as `--trusted-identity` (check 0 of section 12.5).
8. **Trust root.** F24 holds one literal constant `REG2_PR_B_MERGE_SHA` (40 lowercase hex), written in PR-D, and takes the root from nothing else: not from an argument, an environment variable, a file, an artifact or an API answer. The value is the `merge_commit_sha` that `GET pulls/<number of PR-B>` reports. Before approving the PR-D head, G and O each read it there, require its second parent to be the head SHA named in O's PR-B approval, require it to equal the stage ST-2 record, and name it in their approvals. F24 requires: `MERGE_COMMIT_SHA` in `REG2_BINDING.txt` at `head_sha` equals the constant; every path of the registered set has at `head_sha` the blob it has at the constant; F7 at `GITHUB_WORKFLOW_SHA` has that blob too. The registered SHA-256 values are read from the two hash files at the constant.

#### F21 — `research/trend-setup/run_official_reg2.py` (class O: recording runner)

| Field | Required content |
|---|---|
| Proposed path | `research/trend-setup/run_official_reg2.py` |
| Purpose | Start the REG2 evaluator **unchanged** and keep, during that same run, the exact decoded text of every successful response the frozen loader receives and the type and message of every failed call, so that the diagnostic can explain exactly the input of the official verdict. **Classification: O — output-only instrumentation of the official path** (section 11.1 row 29). The evaluator F1 stays an identity-only copy |
| Source | this plan, section 12.3 |
| Version | `run-official-reg2-1` |
| Hash | **Yes**: line 3 of F2; named in the prereg §10 and the binding file; registered-set member |
| Code boundary (exhaustive) | (1) Stops unless it runs isolated (`sys.flags.isolated`; the workflows use `python -I -B`, so its own directory is not on `sys.path` at start-up). Before importing anything from that directory it stops if the directory holds a symbolic link, a sub-directory other than `__pycache__`, a file ending in `.pyc`, `.pyo`, `.pyd` or `.so`, or a `.py` file named like a standard-library module or `numpy`, and it stops if `trendsetup`, `trendsetup_v1` or `evaluate_trend_steps_reg2` is already a key of `sys.modules`. It then checks `trendsetup.py`, `trendsetup_v1.py` and `evaluate_trend_steps_reg2.py`, all three before any of them runs: each exists, is a regular file by `lstat`, and the SHA-256 of the bytes read equals its line in the hash files of the workflow's hash step. It loads each module, in that order, from exactly those bytes, held in memory and not read again, with its own loader (a subclass of `importlib.abc.InspectLoader`), under its usual name and `__file__`, so that no path search and no cached bytecode is used; the `import` statements of the frozen modules then find them in `sys.modules`. Before `main` it requires that `sys.modules[name]` is, for each of the three, the very module object it created and executed, and that `trendsetup_v1.T` and `evaluate_trend_steps_reg2.T` are that `trendsetup` object and `evaluate_trend_steps_reg2.V` is that `trendsetup_v1` object. As a second control only, the `__spec__.origin` of each is `<own directory>/<name>.py` and no other module in `sys.modules`, apart from F21 itself, was loaded from that directory. (2) Passes `sys.argv` to `evaluate_trend_steps_reg2.main` **unchanged**. (3) Before that call replaces the *module attribute* `trendsetup_v1.load_universe_v1` by a wrapper; the evaluator reads it at call time (`EVAL` L444, `V.load_universe_v1(end + DAY_MS)`). The wrapper calls the original with the **same arguments** and passes as `http_get` a **recorder** around the frozen `trendsetup.default_http_get`. (4) The recorder calls the real function, appends one record per call (sequence number, URL, host, UTC time, outcome, SHA-256 of the returned text, byte count, the full text or the exception type and message; any error while writing a record is caught inside the recorder, sets the `incomplete` flag and never reaches the loader) to an append-only file, and returns exactly the same text or re-raises exactly the same exception. (5) After `main` returns or raises, the runner restores the attribute, writes `manifest.json` and `SHA256SUMS` into its **own** snapshot directory `eval_reg2_snapshot_out/` (never into the evaluator's `--out` directory), reads — never writes — the evaluator's two output files only to record their SHA-256, prints one line `SNAPSHOT_MANIFEST_SHA256=<hex>` to **stderr** (never to stdout, so that the evaluator's stdout stays byte-identical), and finishes with the evaluator's exit status (or raises the evaluator's exception). It calls no verdict function, no `paper_track`, no `window()` |
| Change forbidden | Any retry, sleep, host change, extra request, caching, mutation of arguments or results, change of environment variables (the official-context check of `EVAL` L70 stays as it is), any write outside its snapshot directory, any print of results |
| Why it cannot change the verdict | See 12.3.2: the recorder is a transparent pass-through; the wrapper returns the very objects the frozen loader returned; the evaluator's code after loading is untouched; the evaluator bytes are proven identity-only by F-2; the differential tests F22 compare evaluator-direct with evaluator-via-runner byte for byte |
| Snapshot schema | `reg2-snapshot-1`: `raw_responses.jsonl` (call order), `manifest.json` (schema, runner version, `GITHUB_RUN_ID`, `GITHUB_RUN_ATTEMPT`, `GITHUB_SHA`, `GITHUB_REF`, `GITHUB_WORKFLOW_REF`, `GITHUB_WORKFLOW_SHA`, UTC start and end, counts of calls/ok/error, SHA-256 of `raw_responses.jsonl`, SHA-256 and byte length of the evaluator's output files, evaluator exit status), `SHA256SUMS` |
| Failure rule | If `main` succeeded but the snapshot cannot be completed (no call recorded although a verdict exists, write error), the runner exits **3** after the verdict files have been written and left untouched: the verdict stands as produced, D3 cannot be met for that run, and whether an unchanged re-run is allowed is U5/U14 — never worked around |
| Size | **Not measured** (no market data was fetched for this plan). Each loader page is one JSON response of up to 1,000 daily rows; 26 coins over roughly 2017 to the window end need a few pages each. An order of magnitude of single-digit megabytes compressed is an *estimate*, not a measurement; the first official run measures it. The artifact retention is 90 days (`WF-EVAL` L85 style); U14 decides archival |
| Tests | F22 (13.4A) and the forward-substituted frozen workflow tests (13.4) |
| Reviewer | G reads the whole file line by line and runs the differential tests itself (13.3 item 9) |
| Owner approval | With PR-A (open item U13: acceptance of the architecture) |

#### F22 — `research/trend-setup/test_run_official_reg2.py`

| Field | Required content |
|---|---|
| Proposed path | `research/trend-setup/test_run_official_reg2.py` |
| Purpose | Differential and transparency tests of F21 (RUN-1 to RUN-10, section 13.4A), synthetic only, no network |
| Hash | Registered-set member |
| Change allowed | New tests |
| Change forbidden | Network, market data, editing a frozen file |
| Reviewer | G (inspection and own differential run) |
| Owner approval | With PR-A |

#### F23 — `research/trend-setup/test_frozen_data_behaviour_reg2.py`

| Field | Required content |
|---|---|
| Proposed path | `research/trend-setup/test_frozen_data_behaviour_reg2.py` |
| Purpose | Characterisation tests of **frozen** behaviour that the existing frozen tests do not cover: data-integrity cases of the loader (DI-1 to DI-10, 13.2A) and comparator 2 (CMP-1 to CMP-8, 13.2B). Each test is written to pass on the frozen code **as it is**; a test never expects a change of behaviour and no frozen file is edited |
| Hash | Registered-set member |
| Change allowed | New tests |
| Change forbidden | Any expectation that differs from the behaviour of the frozen source; any skip (a disagreement with the author-run experiment of 2026-12-12 is reported to G, never silently adjusted) |
| Reviewer | G |
| Owner approval | With PR-A |

### 7.4 What REG2 deliberately does not create

No REG2 descriptive paper-track workflow (reviewer decision Q5); no new seeded-bug harness before registration (Q4); no new folder structure (Q3); no REG2 copy of the strategy; no new `RUN_REQUEST_*` file; no change to `RUN_REQUEST_V1.txt` (any change would trigger `WF-SNAP` on a research branch); **no instrumentation inside the evaluator** — the recording is done by the separate runner F21 so that F1 stays a byte copy with identity substitutions only.

---

## 8. Dependency graph

### 8.1 Order of events (what must exist before what)

```mermaid
flowchart TD
    P0["Plan approved: G approves exact bytes, O approves"] --> A1["PR-A first commit: approved plan, docs only"]
    P0 --> S9["Owner decisions D9 to D11: disable three old workflows in the Actions settings"]
    A1 --> A2["PR-A: REG2 code, recording runner, tests, workflows, old-workflow block"]
    A2 --> A3["G reviews exact PR-A head, O approves that SHA"]
    S9 -.->|recommended| A3
    A3 --> A4["O merges PR-A"]
    A4 --> B1["PR-B opened as Draft: prereg REG2 + D_MIN_REG2"]
    B1 --> B2["O posts D1 to D8 himself as PR comments"]
    B2 --> B3["C copies comment URLs and UTC times into the prereg"]
    B3 --> B4["Commits stop; C reports the head SHA"]
    B4 --> B5["G reviews exactly that SHA"]
    B5 --> B6["O approval names the SHA; C verifies head unchanged"]
    B6 --> B7["O merges PR-B with a merge commit"]
    B7 --> E["E0 = merged_at of PR-B read from the API"]
    E --> C1["PR-C: E0_REG2.txt + REG2_BINDING.txt"]
    C1 --> C2["G reviews exact PR-C head, O merges"]
    C2 --> D1["PR-D: diagnostic package that replays a snapshot, synthetic tests only"]
    D1 --> DR["G approves the exact PR-D head; O approves that SHA and merges"]
    DR --> Q["Quiet period: no research workflow, no peeking"]
    Q --> G8["Gate 8: earliest evaluation time reached, O dispatches the official run"]
    G8 --> R1["Recording runner starts the REG2 evaluator unchanged and records every loader response"]
    R1 --> R2["Verdict files and input snapshot uploaded as two artifacts, hashes printed"]
    R2 --> R3["C records the hashes, and copies the snapshot as U14 decides, before retention ends"]
    R3 -->|only after exit 0 and success| R4["F20: F24 fetches and checks the artifacts, F17 replays them without network, listing only"]
```

A later node never starts before the node above it is finished. In particular: no PR-B before PR-A is merged (the prereg hashes the merged PR-A files); no E0 before PR-B is merged; no PR-C before `merged_at` is read; no official run before PR-D is merged (section 12.6); no diagnostic run before the official run it explains has completed. The owner decisions D9–D11 are recommended **before** PR-A is merged (6.3).

### 8.2 File dependencies (which file names or hashes which)

```mermaid
flowchart LR
    V1["trendsetup_v1.py and trendsetup.py (frozen)"] --- H1["CODE_SHA256_V1.txt (frozen)"]
    EV["evaluate_trend_steps_reg2.py (F1)"] --> V1
    RUN["run_official_reg2.py (F21)"] --> EV
    RUN --> V1
    EV --> DM["D_MIN_REG2.txt (F14)"]
    EV --> E0["E0_REG2.txt (F15)"]
    H2["CODE_SHA256_EVAL_REG2.txt (F2)"] --> EV
    H2 --> BIND["verify_reg2_binding.py (F5)"]
    H2 --> RUN
    PRE["PREREG_TREND_STEPS_v1_REG2.md (F13)"] --> H2
    PRE --> H1
    PRE --> WF["run-trend-eval-reg2.yml (F7)"]
    PRE --> OLD["run-trend-eval.yml, blocked (F9)"]
    PRE --> DM
    BF["REG2_BINDING.txt (F16)"] --> PRE
    BIND --> BF
    BIND --> E0
    BIND --> GH["GitHub REST API: PR, merge commit, merged_at"]
    WF --> BIND
    WF --> RUN
    RUN -. writes .-> SNAP["input snapshot of the official run"]
    DIAG["diagnose_uncounted_days_reg2.py (F17, not registered, no network)"] -. reads only .-> LOCAL["checked local copy and trusted identity file"]
    DIAG --> V1
    DIAG --> EV
    DWF["run-trend-diagnostic-reg2.yml (F20, not registered)"] --> FETCH["fetch_official_run_reg2.py (F24, not registered, the only network code of the diagnostic)"]
    DWF --> DIAG
    FETCH --> BF
    SNAP -. uploaded by F7 .-> ART["job log and artifacts of the official run, on GitHub"]
    FETCH -. reads .-> ART
    FETCH -. writes .-> LOCAL
```

An arrow means "names, reads or hashes"; a dotted arrow is a data flow at run time. There is **no cycle**: F1, F2, F5, F7, F9, F21 (PR-A) come first and contain no hash of anything that is created later; F13 (PR-B) carries their hashes; F16 (PR-C) carries the hash of F13 and the merge commit of PR-B; F17 (PR-D) depends on F1 and F21, and F24 (PR-D) reads F16 and, through the API, registered files; nothing registered depends on F17, F20 or F24. A file never holds its own hash: F2 holds F1, F5 and F21; the prereg holds F7 and F9; the workflow computes its own file hash at run time and compares it with the prereg.

### 8.3 What is unchanged and still depended on

`trendsetup.py` (V0), `trendsetup_v1.py` (V1), `CODE_SHA256_V1.txt`, the 13 frozen files of section 5.2, and `docs/` records are read-only dependencies. REG2 imports V1 and V0 unchanged (`EVAL` L35–36 import `trendsetup` and `trendsetup_v1`; the hash pairs are `EVAL` L117); no REG2 file edits them.

---

## 9. Design for deactivating the old workflow

### 9.1 Problem and options

**Problem.** `run-trend-eval.yml` on `main` (`WF-EVAL`, SHA-256 `eff3d240…cf923`, Git blob `7afec64561eb7536a07dfe6688a3a8d2a67a4b8f`) is a `workflow_dispatch` workflow that reads `specs/trend-setup/E0.txt`. That file holds the attempt-1 E0 `2026-12-04T11:03:16Z` and ends `2027-12-04T00:00:00Z`, `2028-12-04T00:00:00Z`, `2029-12-04T00:00:00Z` (`E0.txt` L1–4). After the first window closes, an accidental or hurried dispatch would produce an "official" verdict from an attempt whose status is `NOT_REGISTERED_AT_E0` and `OFFICIAL_EVALUATION = NOT_AUTHORIZED` (`RECON` §6; `ROADMAP` L133). The reviewer (decision Q6) requires a fail-closed block that does not depend on anybody remembering.

**Facts that constrain the design** (all re-checked on 2026-12-08):

| # | Fact | Source |
|---|---|---|
| K1 | A job skipped by `if:` reports `Success`, not failure | GitHub docs, "Using conditions to control job execution" (section 3.3) |
| K2 | Frozen tests read the old workflow file and assert strings and ordering: `workflow_dispatch`, `specs/trend-setup/E0.txt`, `specs/trend-setup/D_MIN.txt`, `sha256sum -c CODE_SHA256_V1.txt`, `sha256sum -c CODE_SHA256_EVAL.txt`, `test_evaluate_trend_steps.py`, `test_trendsetup_v1.py`; absence of `--label` and `--d-min `; the repo and workflow-ref checks before the first `actions/checkout`; the branch check before the first `Official evaluation`; every workflow pins `numpy==2.5.3` | `TESTS` L452–500 |
| K3 | `PREREG` §10 pins only the evaluator, V1 and V0 hashes; the old workflow hash `eff3d240…` appears only in the inventory | `PREREG` L78–83; M8 |
| K4 | The snapshot workflow is a push trigger on `research/trend-setup-**` branches that touch `RUN_REQUEST_V1.txt`; it prints the V1 paper track since the attempt-1 E0 up to `STEP3_END` | `WF-SNAP` L4–9, L42–50 |
| K5 | A push-triggered workflow runs the version of the file at the pushed commit, on any branch, merged or not | GitHub docs (section 3.3) |
| K6 | Three remote branches still carry the unblocked `run-trend-eval.yml` (`eff3d240…`) and `run-trend-setup-v1.yml` (`c05f48f4…`): `research/trend-setup-2026-11-20`, `research/trend-setup-dmin-analysis`, `research/trend-setup-e0` | `git branch -r`; section 3.1 |
| K7 | The evaluator and its tests are frozen and cannot be edited | section 5.2 |
| K8 | **A disabled workflow does not respond to its triggers**; disabling keeps the file | GitHub docs, VERIFIED (section 3.3) |
| K9 | The documentation does not say whether a disabled state applies to copies of the same workflow path on other branches; it cannot be tested without a push | section 3.3 (NOT VERIFIED) |
| K10 | A fourth push-triggered workflow, `run-dmin-analysis.yml` (id 441437744), is active but its file exists only on `origin/research/trend-setup-dmin-analysis`; it triggers on `research/trend-setup/DMIN_ANALYSIS_REQUEST.txt` on `research/trend-setup-**` | M11; `git show` of the branch |

**Options.**

| Option | Preserves history | Frozen hashes and tests | Reproducibility of attempt 1 | Manual dispatch | REG2 workflow | Accident risk | Verdict |
|---|---|---|---|---|---|---|---|
| **O1. Unconditional first step that prints the reason and runs `exit 1`** (Q6) | Yes; file stays, history intact | Changes the inventory hash `eff3d240…` only; K2 constraints satisfied by wording (9.2); K3: no pinned hash changes | Attempt-1 workflow text stays recoverable from any commit up to `90062d29`; it cannot run from `main` any more (intended) | Still dispatchable, but every run fails at step 1 and shows the reason | Untouched; separate file | Lowest: no input, no condition, nothing to forget | **Recommended** |
| O2. `if: false` on the job or steps | Yes | Same as O1 | Same | Dispatch shows a **green skipped** run (K1) | Untouched | **High**: a green run can be read as success | Rejected |
| O3. Remove the `workflow_dispatch` trigger | Yes | **Breaks** `TESTS` L464–466 (`workflow_dispatch` is one of the asserted strings) | Same | A workflow without a trigger cannot be dispatched, but the frozen test fails | Untouched | Low | Rejected (K2) |
| O4. Delete the file | History only | **Breaks** four frozen tests that read the file (`TESTS` L452–500) and therefore the old verify CI (`WF-VERIFY1` L83 runs `test_evaluate_trend_steps.py`) | Lost from `main` | None from `main`; stale branches keep it | Untouched | Low on `main`, none on stale branches | Rejected (K2) |
| O5. Rename the file | History only | Breaks the same tests and `OFFICIAL_WORKFLOW_REF` (`EVAL` L63) | Lost from `main` | Same as O4 | Untouched | Low | Rejected (K2, K7) |
| **O6. Disable the workflow in the Actions settings** (owner decisions D9, D10, D11) | n/a (file and branches untouched) | No file change | Same | **Documented: a disabled workflow does not respond to its triggers (VERIFIED, K8)** | Untouched | Medium-low: a setting is not versioned, not tested in the repository, and anyone with admin rights can re-enable it; **whether it covers stale-branch copies is NOT VERIFIED (K9)** | **Recommended as a separate second layer**; owner action; residual risk recorded if not done |
| O7. Rely on a date guard or on the evaluator refusing | Yes | Needs an evaluator edit (K7) | — | — | — | High | Rejected |
| O8. Environment with required reviewers on the old job | Yes | Changes a repository setting; not verified here | Same | Pauses, does not block | Untouched | Medium | Not proposed (setting change, outside this plan) |

**Recommendation: O1 on `main` plus O6 by owner decisions D9–D11.** O1 is fail-closed on `main` because it needs no condition and no input: the first step of the only job fails the run before any file of the repository is checked out. O1 cannot reach the push trigger of the snapshot workflow on the stale branches; O6 is the only measure in this plan that can reach it — *if* GitHub applies the disabled state to those copies (K9, NOT VERIFIED). The plan therefore **does not call the protection complete** until the owner has acted and the residual risk of 9.6 is accepted or removed.

### 9.2 The mechanism (design, not yet implemented)

**Edit F9 — exactly one inserted step, first in the only job.**

```yaml
      - name: BLOCKED - attempt 1 of Trend v1 is closed; this workflow is not an evaluation route
        run: |
          echo "This workflow is permanently blocked and evaluates nothing."
          echo "The first registration attempt (E0 2026-12-04T11:03:16Z) is NOT_REGISTERED_AT_E0 and its evaluation is NOT_AUTHORIZED."
          echo "The only future official route is .github/workflows/run-trend-eval-reg2.yml, after TREND-V1-REG2 is registered and approved."
          exit 1
```

Properties, each a test in section 13.4:

| Property | Reason | Test |
|---|---|---|
| It is the first entry of `steps:` of the only job, before every `uses:` | A failure before checkout means no repository file can influence it; K2 ordering stays true | W-1 |
| It has no `if:`, the job has no `if:`, there is no `continue-on-error` anywhere, no `\|\| true`, and the script ends in `exit 1` | An unconditional hard failure; nothing can turn it green | W-2 |
| The message states the three required facts (first attempt `NOT_REGISTERED_AT_E0`; old workflow blocked; REG2 workflow is the only future official route) | Reviewer decision Q6 | W-3 |
| The step text contains none of `Official evaluation`, `actions/checkout`, `--label`, `--d-min ` | These strings are asserted or counted by frozen tests (K2); `index()` would otherwise find them first | W-3 |
| Removing the inserted step reproduces the baseline file byte for byte | Proves "one step and nothing else" | W-4 |
| The 70 frozen tests, including `WorkflowConsistency`, pass unchanged | K2 | W-5 |
| The step's `run` script, executed in `bash`, exits 1 and prints the reason | Behaviour, not only text | W-6 |

**What still runs after the failure.** The workflow's later steps `Step summary` and `actions/upload-artifact` carry `if: always()` (`WF-EVAL` L76, L81). They execute after the block step but find no `eval_official_out/` (nothing was checked out or evaluated); the summary step skips missing files and the upload step warns "no files found". The run conclusion stays **failure**. These steps are left unchanged, because editing them is outside the "one inserted step" rule; the reviewer can ask for a harmless change in a revision of this plan.

**Header comment.** Lines 2–5 of the old workflow state that it is "the only official route". After the block this comment is false. The plan keeps it unchanged (byte-identical remainder, W-4); the block step's name carries the correction. Whether to add a comment line above the step is raised as U10.

### 9.3 The REG2 workflow (F7): guards and differences from `WF-EVAL`

| # | `WF-EVAL` (attempt 1) | `run-trend-eval-reg2.yml` (REG2) | Why |
|---|---|---|---|
| 1 | Trigger `workflow_dispatch`, input `step` (3 choices) | Same: `workflow_dispatch` only, input `step` only, same three choices | No free parameter (`WF-EVAL` L4; an official run refuses `--label`, `PREREG` L20) |
| 2 | `permissions: contents: read` | `contents: read` and `pull-requests: read`, nothing else | The binding check reads the merged pull request (Q2) |
| 3 | Guards before checkout: repository, `GITHUB_WORKFLOW_REF`, `GITHUB_REF` | Same three, with `GITHUB_WORKFLOW_REF = aminshahsaheb/btc-signal-lab/.github/workflows/run-trend-eval-reg2.yml@refs/heads/main`; plus `GITHUB_EVENT_NAME = workflow_dispatch`; `GITHUB_WORKFLOW_SHA` and `GITHUB_SHA` are printed to the job log and not compared | A dispatch on another ref cannot pass (K5). `GITHUB_WORKFLOW_SHA` and `GITHUB_SHA` have different definitions (section 3.3) and are not compared; after the run F17 and G check the Git blob of F7 at `GITHUB_WORKFLOW_SHA` and at the run's `head_sha` against the approved blob (U11) |
| 4 | `actions/checkout@v4` | `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1), with `persist-credentials: false` and `fetch-depth: 0` so that the merge commit and its tree are present | The binding script reads git objects at the merge commit (10.4) |
| 5 | numpy 2.5.3, Python 3.12 | Same, set up by `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` (v7.1.0) | `EVAL` L40 (`REQUIRED_NUMPY`), frozen |
| 6 | Inputs exist: `E0.txt`, `D_MIN.txt` | `E0_REG2.txt`, `D_MIN_REG2.txt`, `REG2_BINDING.txt`, the REG2 prereg | Names only |
| 7 | `sha256sum -c` of `CODE_SHA256_V1.txt` and `CODE_SHA256_EVAL.txt`; every hash grepped in the prereg | `sha256sum -c` of `CODE_SHA256_V1.txt` (unchanged) and `CODE_SHA256_EVAL_REG2.txt` (now three lines: evaluator, binding script, recording runner); every hash grepped in the REG2 prereg; **plus** the hash of this workflow file and the hash of the blocked old workflow grepped in the prereg | Closes M8 for REG2 |
| 8 | (none) | `python -I -B research/trend-setup/verify_reg2_binding.py` with `GITHUB_TOKEN` in its environment, **after** the hash checks and **before** the tests and the evaluation | Q2 |
| 9 | Synthetic tests: V0, V1, evaluator | V0, V1 (both unchanged), `test_evaluate_trend_steps_reg2.py`, `test_reg2_registration.py`, `test_verify_reg2_binding.py` | The REG2 route tests its own files; attempt-1 evaluator tests stay with the old CI |
| 10 | Evaluation `evaluate_trend_steps.py … --e0-file specs/trend-setup/E0.txt` | Step named `Official evaluation`: `python -I -B research/trend-setup/run_official_reg2.py step2 --e0-file specs/trend-setup/E0_REG2.txt --window 12 --d-min-file specs/trend-setup/D_MIN_REG2.txt --out eval_reg2_official_out` (or `step2 … --window 24`, or `step3 --e0-file … --out …`): the runner passes the arguments **unchanged** to `evaluate_trend_steps_reg2.py`; **no** `--label`, no `--d-min ` | Official run carries no label (`PREREG` L20). The strings the forward-substituted frozen workflow tests look for (`--e0-file specs/trend-setup/E0_REG2.txt`, `--d-min-file specs/trend-setup/D_MIN_REG2.txt`, the hash-check commands, the test file names; `TESTS` L463–471) all remain present in the workflow text; test W-7 asserts it |
| 11 | Artifact `trend-eval-official-<step>`, folder `eval_official_out` | **Two** artifacts, both uploaded with `if: always()`, `retention-days: 90`, by `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` (v7.0.2; the same in F7 and F25; the inputs `archive` and `overwrite` are not set): `trend-eval-reg2-official-<step>-a<run_attempt>` (folder `eval_reg2_official_out`: the verdict files) and `trend-eval-reg2-snapshot-<step>-a<run_attempt>` (folder `eval_reg2_snapshot_out`: the input snapshot, 12.3); the job log and the step summary print the SHA-256 of the snapshot manifest and of the two verdict files; a step after the uploads, named `Record artifact identity`, with `if: always()`, prints to the job log the line `REG2-RECORD-BEGIN run=… attempt=…`, the six lines `KEY=value` that F24 reads (the manifest hash computed from the file) and the matching `REG2-RECORD-END` line, passing the action outputs through `env:` so that the echoed script never contains such a line | A REG2 artifact cannot be confused with attempt 1; the input of the verdict is kept next to the verdict |
| 12 | Concurrency group `trend-eval-official` | Group `trend-eval-reg2-official`, `cancel-in-progress: false` | Separate |
| 13 | (none) | The workflow contains **no** diagnostic step, and no step other than `Official evaluation` fetches data (through the frozen loader, inside the runner); the diagnostic is a separate workflow (F20) that runs after the official run, from the recorded snapshot | The registered workflow cannot depend on a file created after registration (PR-D) |

**Not in the workflow:** any `if:` that can skip a guard; any network access beyond the evaluator's own frozen data loader, the binding script's `api.github.com` calls and the transfers that set up and close the job (checkout, the pinned actions and the Python runtime they set up, `pip install numpy==2.5.3` and the two artifact uploads); any write permission; any secret.

### 9.4 Tests that fail if the block is wrong

W-1 to W-6 (old workflow), W-7 to W-9 (REG2 workflow), W-10 (snapshot workflow, only if U9 is approved), W-11 (the REG2 verify workflow), W-14 (no weakening construct in F7), W-15 (none in F8 and F25), W-16 (action pins and the runner check of F25). Definitions are in section 13.4. They are author-written; G inspects them independently (section 13.3) and the author-run mutation list of section 13.2 includes "remove the `exit 1`", "move the step after checkout", "add `if: false`", "add `continue-on-error`".

### 9.5 Stale branches, the snapshot workflow and the settings layer (D9–D11)

1. **Stale-branch hazard (K4–K6, K10).** O1 edits only `main`. The three stale branches keep the old files. The `run-trend-eval.yml` copies on those branches cannot be dispatched usefully: the old workflow has **0 runs**, so by the documentation (3.3) it cannot yet be dispatched against another branch, and once it has run (a blocked run on `main` counts) the frozen guards of the copy still reject any ref other than `refs/heads/main` (`WF-EVAL` L37–40) and any `GITHUB_WORKFLOW_REF` other than `…run-trend-eval.yml@refs/heads/main` (L33–36); which file version GitHub runs for such a dispatch is NOT VERIFIED, so the plan treats the guards, not that behaviour, as the protection. The **snapshot** workflow is different: it is push-triggered with no guard, and a push of `RUN_REQUEST_V1.txt` on a stale branch (or on any new `research/trend-setup-*` branch cut from an old base) runs the version at that commit and prints the attempt-1 forward paper track. The same kind of hazard exists for `run-dmin-analysis.yml` on the preserved D_min branch (a push touching `DMIN_ANALYSIS_REQUEST.txt`).
2. **What each layer does and does not protect.**

| Layer | Protects | Does **not** protect |
|---|---|---|
| F9 block step in `run-trend-eval.yml` on `main` (O1; Q6) | Every run of that file as it is on `main` and on branches cut from `main` after PR-A: it fails at step 1 | The three stale-branch copies of the old file (they keep the old text) |
| F10 block step in `run-trend-setup-v1.yml` on `main` (U9; optional; version-controlled) | Every `research/trend-setup-**` branch cut from `main` after PR-A (the workflow never runs on `main`) | The three stale branches. It is a defensive layer, **not** a replacement for D9 |
| **D9** — disable `run-trend-setup-v1.yml` (id 435000364) | All triggers of that workflow on `main` (documented: a disabled workflow does not respond to its triggers). On the stale-branch copies the effect is **expected but NOT VERIFIED** (K9) | Not versioned; not tested in the repository; anyone with admin rights can re-enable it |
| **D10** — disable `run-trend-eval.yml` (id 440790168) | The dispatch route of the attempt-1 official evaluation (second layer behind F9) | Same limits as D9 |
| **D11** — disable `run-dmin-analysis.yml` (id 441437744) | A push that would re-run the unapproved D_min analysis on the preserved branch (same NOT VERIFIED limit for branch copies) | Same limits as D9 |
| Standing rules | No push touching `RUN_REQUEST_V1.txt` or `DMIN_ANALYSIS_REQUEST.txt`; no REG2 branch matching `research/trend-setup-**`; C never touches the three stale branches | A mistake by a person; the rules are not mechanical |
| Deleting the stale branches (`D-CLEAN-1`, owner-only) | Would remove the hazard at its root | **Not proposed**: `research/trend-setup-dmin-analysis` must be preserved and C never deletes a branch |

3. **If the owner does not approve D9–D11:** the plan records the residual risk (R-STALE, R-SNAP, R-OLDWF): a push on a stale branch can start the old snapshot or D_min workflow, and the plan states it openly; it does **not** call the protection complete, closed or fail-closed. Gate 3 then carries the explicit note "D9/D10/D11 not done".
4. **The F10 edit stays optional (U9).** What it does: on a new `research/trend-setup-**` branch cut from `main` after PR-A the snapshot workflow fails at step 1 (it has no trigger on `main`). What it does not do: reach the stale branches, or replace D9. If the owner approves D9 and the state is `disabled_manually`, F10 is a redundant but versioned second layer; G decides whether it is worth one more edited frozen workflow hash (U9).
5. **Not changed by this plan:** repository settings, branch protection, rulesets, secrets, branches. The Actions-settings changes D9–D11 are the **owner's** actions; C reads their state and never performs them (6.1 rule 6).

### 9.6 Residual risks of this mechanism

| Risk | Statement |
|---|---|
| The block is a file edit | Anyone who can merge to `main` can later remove it. The REG2 binding check lists the blocked old workflow in the registered set (section 7.2) so that a removal after PR-B makes the official REG2 run refuse; it does not stop a run of the old workflow if the block were removed, which is why W-1 to W-6 run in CI on every pull request that touches it (F8 path filter) |
| `if: always()` steps | They still run and report nothing (9.2); cosmetic |
| Stale branches | Reduced **only** if D9–D11 are done, and then only to the extent that GitHub applies a disabled state to branch copies of the workflow (NOT VERIFIED, K9); otherwise not reduced. Never called closed |
| The settings layer | A disabled state is a setting: anyone with admin rights can re-enable it, and the authenticated session cannot prove who did. C reads `state` at every Gate 0; an unexpected `active` state is stop condition S-18; the owner reads the Actions list |
| The ruleset has 0 required approvals and no required checks | A change to `main` is not mechanically gated (R-RULESET, section 15); the owner decision `D-RULESET-1` is separate |

---

## 10. E0 and the calendar-window procedure

### 10.1 The single event that defines E0

| Statement | Content |
|---|---|
| **E0 is** | The exact `merged_at` timestamp of the pull request that registers REG2 (PR-B), as returned by `GET /repos/aminshahsaheb/btc-signal-lab/pulls/{number}` after the merge, in UTC with second precision (`YYYY-MM-DDTHH:MM:SSZ`). The preregistration already says "`E0` is the merge instant" (`PREREG` L15); this plan makes the instant precise |
| **E0 is not** | the time of any commit (author, committer or merge commit); the time of a push; the start or end of a workflow run; the time C or G read the value; the time of PR-A or PR-C; a time agreed in a message; a rounded or estimated time; any value written before PR-B has merged |
| **Who reads it** | C reads it from the API once after the merge and writes it into PR-C; G reads it independently from the API before approving PR-C; the binding check (10.4) reads it again at every official run. Two independent reads must agree to the second or the procedure stops (10.9) |
| **Where it is stored** | `specs/trend-setup/E0_REG2.txt` (F15) and `MERGED_AT=` in `specs/trend-setup/REG2_BINDING.txt` (F16), both created in PR-C |
| **What is never written in this plan** | an actual future E0, an actual future window end or an actual future evaluation date for REG2. Section 10.6 uses only past dates and symbols |

### 10.2 Evidence that commit time and `merged_at` differ

Read on 2026-12-08 from the GitHub API for the attempt-1 and documentation pull requests (the same check as mismatch M4):

| PR | `merged_at` | Merge-commit time | Difference |
|---|---|---|---|
| #45 | `2026-12-04T11:03:16Z` | `…11:03:15Z` | 1 s |
| #47 | `2026-12-04T22:04:18Z` | `…22:04:16Z` | 2 s |
| #48 | equal | equal | 0 s |

So "the merge time of that very commit" (`PREREG` L74) is not a well-defined second; using a commit time would sometimes give a different E0 than the API's `merged_at`. The REG2 preregistration says `merged_at` and nothing else (text correction C-F, section 11.3).

### 10.3 Why PR-B and PR-C are separate

| Question | Answer |
|---|---|
| Can `E0_REG2.txt` be in the registering PR? | **No.** E0 is `merged_at` of that PR, which does not exist until the merge. A file inside the PR cannot contain the PR's own merge instant. Any E0 written before the merge would be a guess (forbidden) |
| Could E0 be defined as the merge time of the PR that contains `E0_REG2.txt`? | The same circle: that PR cannot contain its own merge instant either. Rejected |
| Could a tag, a release or a registration workflow run define E0? | A run time or tag time is not the merge event; the reviewer required the exact `merged_at`. Rejected |
| What lies between E0 and PR-C's merge? | A gap of some hours or days in which the registration (prereg and all REG2 code) is complete and merged, and only the E0 bookkeeping file is missing. No evaluation can start in this gap: the official workflow needs `E0_REG2.txt` and the earliest possible evaluation is one calendar year away (10.7) |
| Do days in the gap count? | Yes: the window is defined by E0, not by PR-C. The days in the gap are ordinary window days |
| What does PR-C change? | Only F15, F16 and records. It must not touch any registered-set file; the binding check refuses if it did (10.4, check 8) |
| What if PR-C contains a wrong value? | If it is found before PR-C merges, PR-C is corrected or closed. If it is found after, the official run refuses (binding check) and the procedure stops under 10.9; it is not repaired by editing |

### 10.4 The binding check (F5, F16, F15)

**Purpose.** The evaluator cannot prove that `E0` equals the pull-request merge time (`PREREG` L20: "the reviewer checks both against the GitHub record"). Reviewer decision Q2 turns that manual check into a mechanical one that runs before every official evaluation.

**`REG2_BINDING.txt` (F16) — exact fields** (one `KEY=value` per line, no other keys, created in PR-C; the values below are placeholders):

```
REPO=aminshahsaheb/btc-signal-lab
PR_NUMBER=<integer: the number of PR-B>
BASE_REF=main
MERGE_COMMIT_SHA=<40 lowercase hex>
MERGED_AT=<YYYY-MM-DDTHH:MM:SSZ exactly as the API returns it>
APPROVED_HEAD_SHA=<40 lowercase hex: the PR-B head named in the owner approval>
PREREG_SHA256=<64 lowercase hex: sha256 of the prereg blob at MERGE_COMMIT_SHA>
```

The REG2 preregistration (F13) carries one machine-readable line `REG2_REGISTRATION_PR=<integer>` that names its own PR-B (the number is known as soon as the Draft is opened), so the binding file is cross-checked against a number that was committed **before** the merge.

**`verify_reg2_binding.py` (F5) — checks, in this order; any failure prints the reason and exits 1.**

| # | Check | Refusal test (section 13.5) |
|---|---|---|
| 1 | The environment is an official REG2 context: event `workflow_dispatch`; repository and ref `refs/heads/main`; `GITHUB_WORKFLOW_REF` is the REG2 workflow at `main` | B-1 (event), B-2 (repo) |
| 2 | `REG2_BINDING.txt` exists, has exactly the seven keys, each of the stated format | B-3 (missing file), B-4 (malformed) |
| 3 | `PR_NUMBER` equals `REG2_REGISTRATION_PR` in the prereg | B-5 (wrong PR number) |
| 4 | API `GET pulls/{PR_NUMBER}`: `merged` is true; `base.ref` equals `BASE_REF`; `base.repo.full_name` equals `REPO`; `merge_commit_sha` equals `MERGE_COMMIT_SHA`; `merged_at` equals `MERGED_AT`; `head.sha` equals `APPROVED_HEAD_SHA` | B-6 (unmerged), B-7 (wrong repo), B-8 (wrong base), B-9 (wrong merge commit), B-10 (wrong merged timestamp), B-11 (wrong approved head) |
| 5 | Git: `MERGE_COMMIT_SHA` exists, is an ancestor of the commit being run, has exactly two parents, and its second parent equals `APPROVED_HEAD_SHA` (a merge-commit merge; a squash or rebase merge is refused, reviewer decision Q7) | B-12 (merge commit missing or not an ancestor), B-13 (not a merge-commit merge) |
| 6 | `sha256` of `PREREG_TREND_STEPS_v1_REG2.md` **as stored in `MERGE_COMMIT_SHA`** equals `PREREG_SHA256`, and the file in the working tree is byte-identical to it | B-14 (wrong hash), B-15 (modified prereg content) |
| 7 | `E0_REG2.txt` exists; its `E0=` equals `MERGED_AT` to the second; it is not the attempt-1 value `2026-12-04T11:03:16Z` and not earlier than it; its three ends equal 00:00:00Z of the E0 date plus 12, 24 and 36 calendar months under the rule of 10.5, **recomputed independently inside the script** | B-16 (missing E0 file), B-17 (wrong E0), B-18 (wrong end date), B-19 (attempt-1 value) |
| 8 | Registered set unchanged: every path of the registered set (section 7.2) is byte-identical between `MERGE_COMMIT_SHA` and the running commit (`git diff --quiet MERGE_COMMIT_SHA <running commit> -- <path>`), and `E0_REG2.txt` and `REG2_BINDING.txt` are **absent** from the tree of `MERGE_COMMIT_SHA` (they were created after registration) | B-20 (registered file modified after merge), B-21 (E0 file already in merge commit) |
| 9 | Prints, to the log and the step summary: PR number and URL, merge commit, `merged_at`, approved head, prereg hash, hashes of the evaluator, the binding script and the workflow | B-22 (output complete) |

The twelve refusal cases the reviewer listed (wrong PR number, unmerged PR, wrong repository, wrong base, wrong merge commit, wrong merged timestamp, wrong prereg hash, modified prereg content, wrong E0, wrong end date, missing binding file, missing E0 file) are B-5, B-6, B-7, B-8, B-9, B-10, B-14, B-15, B-17, B-18, B-3 and B-16. The others are additions by this plan.

**Properties.** Standard library only; the GitHub transport is an injectable function so that the tests use a fake transport and never touch the network (F6); API errors, a missing field, an unexpected value type, a non-200 status or a rate-limit answer all **fail closed**; the script calls only `api.github.com` with `GET`; it uses `GITHUB_TOKEN` with `contents: read` and `pull-requests: read` only; it writes nothing except to the log and the step summary.

**Placement.** The check is a **workflow step**, not part of the evaluator (decision U8). Reason: the REG2 evaluator is a byte copy of the frozen evaluator with declared identity substitutions only (F1, reviewer decision Q4); adding a check to it would be a code change that the reverse-substitution test (F-2) could no longer prove harmless. The cost is that a local run of the evaluator does not run the check; this is acceptable because a local run is never official (`PREREG` L20; the evaluator's own `is_official_context`).

**What the check cannot do (stated honestly).**
1. It cannot show *who* clicked "merge". The session token authenticates as the owner (R-IDENT); the procedure, not the code, keeps C from merging or dispatching.
2. It cannot show that G reviewed or that the owner approved; the ruleset requires zero approvals (R-RULESET). The approval record is the owner's comment naming the exact SHA, quoted in the prereg, and the reviewer's report.
3. It relies on GitHub's own record of `merged_at`; it cannot detect a fault on GitHub's side.
4. It does not check the strategy: the strategy hash is checked by `sha256sum -c CODE_SHA256_V1.txt` and the prereg grep (9.3, rows 7–8).

### 10.5 Calendar-window rules (frozen, restated; source `PREREG` L15–19, `EVAL` L144–184, L200–224, L442)

| # | Rule | Source |
|---|---|---|
| 1 | Every time is UTC. No local time zone is used anywhere | `PREREG` L15; `EVAL` L187 (`_parse_ts`, exact `…Z` format) |
| 2 | The E0 date `d0` is the UTC calendar date of `merged_at` | `EVAL` L158–161 (`expected_ends`) |
| 3 | Each end is **00:00:00Z of `d0` plus 12, 24 or 36 calendar months** and is **exclusive** | `PREREG` L15; `EVAL` L158–161 |
| 4 | Adding months keeps the day number and the month; 12, 24 and 36 months always land in the **same month** of a later year, so the day numbers 30 and 31 always exist and "month end" needs no special rule. The only date that can fail to exist is **29 February** in a target year without one, and it becomes **1 March** | `EVAL` L144–152 |
| 5 | Day `j` is counted only if `E0 < t[j] < END`, where `t[j]` is 00:00:00Z of day `j` (the instant at which the weight of day `j` is decided). The decision is strictly after E0; the open time is strictly before the end | `PREREG` L16, L19; `EVAL` L200–224 |
| 6 | Day `j` needs an open at `j+1`, so the last counted day is the one that opens one day before `END`, and its return ends at the open of `END` | `PREREG` L19; `EVAL` L200–224 (grid positions 2 to n−2) |
| 7 | The E0 date itself is never a counted day (its open is at or before E0 in the day, never after) | follows from 5 |
| 8 | The number of calendar days `L = (END date − d0) − 1` | confirmed by running the frozen `expected_ends` on a synthetic daily grid on 2026-12-09 (all examples of 10.6 agree: formula and grid count) |
| 9 | A window is a little shorter than its nominal length by the part of the E0 day after E0 | `PREREG` L15 |
| 10 | No end may be edited after the file is committed | `PREREG` L15 |
| 11 | Leap years: a 29 February **inside** a window is an ordinary day and is counted when the other rules count it. Whether it lies inside a given window depends on `d0` (10.6): for `d0 = 2019-02-28` the 29 February 2020 is **outside** the 12M window (end `2020-02-28`) and inside the 24M and 36M windows; for `d0 = 2019-03-01` it is inside all three. A 29 February **as `d0`** changes the end to 1 March of the target year (rule 4): the end is one day later than for an E0 on 28 February of the same year, and so is the first counted day, so `L` is **the same** (365 / 730 / 1095 for both `2020-02-28` and `2020-02-29`, 10.6) | `EVAL` L144–152; recomputed with the frozen functions on 2026-12-13 |

An exhaustive author-run sweep (472,260 date and month-count cases) found no disagreement between the frozen `add_months` and the rule above; this is the author's own check on a rule that GPT approved at head `0a1b7b00…` as part of the evaluator, not an independent verification (limits: section 15, R-REPRO).

### 10.6 Worked examples (past dates and symbols only)

Computed by calling the frozen `expected_ends` and by counting calendar days on a synthetic grid with the frozen day rule (a day counts iff `E0 < t[j] < END`, `t[j]` = 00:00:00Z); no network, no market data. Re-computed for revision 2 on 2026-12-13; the closed form `L = (END date − d0) − 1` and the grid count agree in every cell. The "E0" column is a time of day chosen for the example, not a REG2 value; some example ends lie after today's date only because the example E0 is historical, and none is a REG2 date. The last column states where **29 February 2020** falls, because revision 1 of this plan got that wrong for `2019-02-28`.

| Example E0 (UTC) | 12M end | 24M end | 36M end | L (12M / 24M / 36M) | Note |
|---|---|---|---|---|---|
| `2023-06-01T09:30:00Z` | `2024-06-01T00:00:00Z` | `2025-06-01T00:00:00Z` | `2026-06-01T00:00:00Z` | 365 / 730 / 1095 | The rehearsal E0 file uses the same date, `REHEARSAL_E0.txt` |
| `2020-02-29T12:00:00Z` | `2021-03-01T00:00:00Z` | `2022-03-01T00:00:00Z` | `2023-03-01T00:00:00Z` | 365 / 730 / 1095 | 29 February as `d0`: the fallback to 1 March applies in all three target years |
| `2019-02-28T12:00:00Z` | `2020-02-28T00:00:00Z` | `2021-02-28T00:00:00Z` | `2022-02-28T00:00:00Z` | 364 / 730 / 1095 | 28 February exists in the leap year 2020: no fallback. The 12M window ends at 00:00:00Z of 28 February 2020, so **29 February 2020 is not inside the 12M window** (it is after the end). It **is** inside the 24M window (end `2021-02-28`) and the 36M window (end `2022-02-28`), where it is an ordinary day. This corrects revision 1, which said the 12M window contained it |
| `2019-03-01T12:00:00Z` | `2020-03-01T00:00:00Z` | `2021-03-01T00:00:00Z` | `2022-03-01T00:00:00Z` | 365 / 730 / 1095 | **29 February 2020 is inside all three windows**: inside the 12M window as an ordinary day (it lies between `d0 = 2019-03-01` and the end `2020-03-01`), and inside the 24M and 36M windows. One day later than the `2019-02-28` example: the 12M window gains one calendar day (365 instead of 364) because the end moves past 29 February |
| `2020-02-28T12:00:00Z` | `2021-02-28T00:00:00Z` | `2022-02-28T00:00:00Z` | `2023-02-28T00:00:00Z` | 365 / 730 / 1095 | 28 February of a leap year as `d0`: no fallback; 29 February 2020 (the day after `d0`) is the first counted day and is inside all three windows. Compare the `2020-02-29` row: same `L`, ends one day later |
| `2020-03-01T00:00:01Z` | `2021-03-01T00:00:00Z` | `2022-03-01T00:00:00Z` | `2023-03-01T00:00:00Z` | 364 / 729 / 1094 | One day later than the 29 February example: windows end on the same dates but are one day shorter |
| `2023-12-31T23:59:59Z` | `2024-12-31T00:00:00Z` | `2025-12-31T00:00:00Z` | `2026-12-31T00:00:00Z` | 365 / 730 / 1095 | One second before the UTC date changes; the next second would give `d0 = 2024-01-01` |
| `2026-12-04T11:03:16Z` (attempt 1, a historical value, **not** REG2) | `2027-12-04T00:00:00Z` | `2028-12-04T00:00:00Z` | `2029-12-04T00:00:00Z` | 364 / 730 / 1095 | The three ends of `E0.txt` L2–4; shown only to check the method |

**Symbolic leap cases for REG2.** If the PR-B `merged_at` falls on 29 February (the next such date is in a leap year; this plan does not state which), then every end falls on 1 March of the target year; if it falls on 28 February or 1 March, no fallback applies. Whether a 29 February lies **inside** a given window is decided only by `d0` and the end: it is outside a 12M window whose end is exactly 28 February of that leap year, and inside when the end is 1 March or later (the two examples above). In every case the ends are produced by the rule of 10.5 and re-computed by G by hand. Test E-6 (section 13.5) pins both cases.

### 10.7 Earliest evaluation time (symbolic only)

For a window with end `END` (00:00:00Z of `d0` plus 12, 24 or 36 calendar months): the evaluator refuses to run while `now < END + 1 day` (`EVAL` L442, message "the day after the end has not closed yet"). So:

`earliest evaluation instant = END + 1 day = 00:00:00Z of the date after (d0 + 12, 24 or 36 months)`.

No actual instant is written for REG2 here. For the loader, the frozen code fetches data up to `END + 1 day` (`EVAL` L444). Nobody runs an evaluation, a rehearsal on the REG2 window, or a paper-track print before that instant (the quiet-period rule, `PREREG` L52–54).

### 10.8 Operating guards

1. **Tehran is UTC+3:30.** Between 00:00 and 03:30 local time the local date is one day ahead of the UTC date. E0's date is the **UTC** date of `merged_at`. The owner is asked to merge PR-B away from the UTC date change (00:00:00Z, which is 03:30 in Tehran) — a procedural guard against misreading the date, not a rule of the evaluator: a merge close to midnight is valid and gives a deterministic result (10.6, row 7).
2. The merge method for PR-B is a **merge commit**, no auto-merge, no squash, no rebase; the binding check refuses anything else (check 5). The reason is the PR #48 lesson: a squash creates a new commit whose tree equals the approved tree but whose SHA is not the approved SHA.
3. C does not merge, does not dispatch, does not post D1–D11 and does not change any Actions setting. After the merge C reads `merged_at` and the merge commit SHA (`gh api repos/aminshahsaheb/btc-signal-lab/pulls/<n>`), prints them, and asks G to read them independently before PR-C is opened for review.
4. PR-C is opened only after both reads agree.

### 10.9 Stop conditions of this procedure

The procedure stops, and nothing is merged or run, if any of these holds: PR-B was merged by squash or rebase; the PR-B head at merge time differs from the SHA in the owner approval; `merged_at` read by C and by G differ; the API does not return `merged_at`; the binding script refuses; `E0_REG2.txt` would equal or precede the attempt-1 E0; a registered-set file differs from its state at the merge commit. These are repeated, with the others, in section 17.

---

## 11. Evaluation protocol: attempt 1 compared with the REG2 proposal

### 11.1 Element-by-element comparison

Classes used in the last column: **R** = registration repair (text, names, hashes, decisions, workflow, binding: it fixes how the protocol is registered, not what is measured); **I** = evaluator implementation change (here: identity tokens only); **D** = diagnostic-only (outside the verdict path: runs after the official run, reads only copies, writes elsewhere); **O** = output-only instrumentation of the official path (new code that sits **in** the official run, adds a side record, and by design adds no input to and changes no output of the verdict computation; it is **not** identity-only and **not** diagnostic-only, so it is reviewed as strictly as the evaluator and is part of the registered set; one instance, row 29); **N** = new hypothesis (a change that creates a new chance of a favourable result; **none is proposed**); **—** = no change.

| # | Element | Attempt 1 (source) | REG2 proposal | Must remain the same? | Class |
|---|---|---|---|---|---|
| 1 | Hypothesis | TREND-V1, active; at most 2 active hypotheses (`PREREG` §6, L58) | Same hypothesis; no second slot (reviewer decision Q1) | **Yes** | — |
| 2 | Strategy code | `trendsetup_v1.py` `c2289ef1…`, `trendsetup.py` `e5e17e3d…` (`CODE_SHA256_V1.txt`; `PREREG` L78–83) | Same bytes; D6 | **Yes** | — |
| 3 | Universe | 26 fixed coins (`V0` L30–34); all 26 must load (`PREREG` L20; `EVAL` L88) | Same | **Yes** | — |
| 4 | Costs | `C_SIDE = 0.0008` per side (`V0` L36) | Same | **Yes** | — |
| 5 | Sizing and selection, entry, exit | Policy A; target vol 0.50; vol window 30; `MIN_ACTIVE = 3` (`V0` L36; `V1` `held_weight`, `paper_track`) | Same | **Yes** | — |
| 6 | Data source | Binance public daily klines, hosts `data-api.binance.vision`, `api.binance.com` (`V0` L29); the live record and venue are separate (`PREREG` L9–11) | Same | **Yes** | — |
| 7 | Daily-bar close-time rule (item 4) | `PREREG` L18; `SETUP` §2 | Same; D2 recorded | **Yes** | R (decision recorded) |
| 8 | Missing-data rule | 100% coverage, THIN and UNPRICED days never zero-return, any uncounted day is INCONCLUSIVE (`PREREG` L19, L23, L49) | Same; D3 recorded before registration (closes M5) | **Yes** | R (decision recorded) |
| 9 | Comparator-2 missing-open convention | `PREREG` L23: "a coin whose open is missing is marked at its last observed open and stays at that value with no further return and no exit cost; a fall towards zero after the data end is not modelled". The frozen code (`V1` `_ffill` L230–238, used at L295 of `paper_track`) forward-fills **every** missing open of every coin, internal gaps as well as the opens after the last bar; the interval that ends at a resumed open carries the whole accumulated change; the terminal carry runs to the end of the grid (section 5.1, eight behaviours) | Same bytes, same behaviour. The REG2 text states the behaviour exactly (C-J). D8 is a **proposed** owner decision to accept it exactly as coded; if the owner does not accept it exactly, REG2 stops (S-20). Every carry, resumed-open and carried-base event is listed by the diagnostic (section 12.2) | **Yes** (behaviour); wording made precise | R (disclosure) and D (listing) |
| 10 | Coverage criterion | `COVERAGE_MIN = 1.0` (`EVAL` L39) | Same; D5: never lowered | **Yes** | — |
| 11 | E0 definition | "the merge instant" (`PREREG` L15); "the merge time of that very commit" (L74) | The exact API `merged_at` of PR-B (section 10.1) | Meaning yes; precision added | R |
| 12 | Input and prereg file names | `E0.txt`, `D_MIN.txt`, `PREREG_TREND_STEPS_v1.md` | `E0_REG2.txt`, `D_MIN_REG2.txt`, `PREREG_TREND_STEPS_v1_REG2.md` (Q3) | No (identity only) | R |
| 13 | Window lengths and bounds | 12 and 24 months (Step 2), 36 months (Step 3); ends at 00:00:00Z exclusive; 29 Feb to 1 March (`PREREG` L15; `EVAL` L144–184) | Same; restated in section 10.5 | **Yes** | — |
| 14 | Which days count | `E0 < t[j] < END` and an open at `j+1` (`PREREG` L16, L19) | Same | **Yes** | — |
| 15 | `D_MIN` | 0.30, an owner-selected policy threshold, not a statistical result (`PREREG` L29); chosen "on delegation" (M3) | 0.30; D1 explicit. Not claimed optimal. The historical analysis returned 0.35 and its F4 part is NOT VERIFIED (`DMIN`; `ROADMAP` L136): it is **not** evidence and is not used | **Yes** (value) | R (decision replaces delegation) |
| 16 | Step 2 verdict logic | PASS if `MDD_rule / MDD_hold < 0.6` with `MDD_hold >= D_min`; INCONCLUSIVE and one extension to 24 months if `MDD_hold < D_min` (`PREREG` L35, §3) | Same | **Yes** | — |
| 17 | Step 3 verdict logic and bootstrap | Circular block bootstrap, block 30, 10,000 resamples, seed 20261201, 5th and 95th percentiles, numpy 2.5.3; FAIL, PASS, NOT PROVEN, INCONCLUSIVE in the stated order (`PREREG` L40–49; `EVAL` L38–46) | Same | **Yes** | — |
| 18 | Evaluator code | `evaluate_trend_steps.py` `d2a024f0…`, 70 tests, approved at head `0a1b7b00…` (`RECON` L38–41) | `evaluate_trend_steps_reg2.py`: byte copy with declared identity substitutions (F1); new hash | No (identity tokens only; proof by reverse substitution) | I |
| 19 | Evaluator tests | `test_evaluate_trend_steps.py`, 70 tests | 70 tests by forward substitution plus REG2 identity and registration tests (F3, F4) | No (additions only) | I |
| 20 | Official route | Manual workflow `run-trend-eval.yml` (`PREREG` L20) | `run-trend-eval-reg2.yml` only; old workflow blocked (section 9) | No | R |
| 21 | Link between `E0` and the real merge event | Manual: "the reviewer checks both against the GitHub record" (`PREREG` L20) | Mechanical binding check before every official run (section 10.4) | No (new control) | R |
| 22 | Reporting of uncounted days | The official report lists counts by cause only (`PREREG` L48; `ROADMAP` L137) | Official report unchanged. A separate diagnostic lists every uncounted day, asset, source and cause and every comparator-2 event (section 12). It explains **the exact input of the one official run** by replaying a snapshot of that input recorded during that run; it never downloads data again (12.3). The recording is row 29 | The official report: **yes** | D |
| 23 | Mutation ("seeded-bug") evidence | 61 evaluator and 28 v1 mutants, author-reported, not independently re-run (`RECON` L41) | Not reproducible: the harness is not in the repository and is not claimed as evidence; no new harness before registration (Q4, C-C) | — | R (disclosure) |
| 24 | Quiet period and no peeking | `PREREG` L52–54 | Same; the diagnostic and every other run respect it (12.6) | **Yes** | — |
| 25 | Hypothesis budget | `PREREG` §6 | REG2 reuses the TREND-V1 slot | **Yes** | — |
| 26 | Live use | Separate; the owner's written acceptance of the Policy A risk is a live-use condition (`PREREG` L64–66) | Same; D7 states that REG2 authorises none of it | **Yes** | R (scope statement) |
| 27 | Review and merge procedure for the registration | Not specified in the preregistration | Draft PR, owner decisions first, exact-SHA review and approval, merge commit, no auto-merge, `merged_at` read after (Q7) | No | R |
| 28 | Statuses stated in the text | "Eighth draft, awaiting the reviewer" (L72); "owner to confirm" (L75); delegation (L29, L74) | Replaced by REG2 status, decisions D1–D8 and registration history | No | R |
| 29 | Record of the official run's input | The frozen evaluator calls the frozen loader, which downloads the data; nothing of what was downloaded is kept except the per-coin data hashes in the report (`V1` L135–152; `EVAL` L377, L444; M12) | The official workflow F7 starts the evaluator through the recording runner F21, which keeps the exact decoded text of every successful response and the type and message of every failed call, in the same run (section 12.3); the evaluator F1 is still an identity-only copy | The verdict computation: **yes**. The route to it: **no**, F21 now sits in it | O |

### 11.2 Classification result

- **R** (registration repair): rows 7, 8, 9, 11, 12, 15, 20, 21, 23, 26, 27, 28.
- **I** (evaluator implementation change, identity tokens only): rows 18, 19.
- **D** (diagnostic-only): rows 9 (listing part) and 22.
- **O** (output-only instrumentation of the official path): row 29 — the recording runner F21. This is the one element of REG2 that is neither text, identity, nor outside the official path. It is declared openly so that no reader mistakes REG2 for "text and names only". It changes no value that feeds the verdict (12.3.2); it is proposed because a diagnostic that must explain the **exact** input of the official run cannot exist without a record made **during** that run (12.1). If G or the owner does not accept class O in the official path, the alternative is that D3 cannot be guaranteed (stop condition S-21), never a re-download.
- **N** (new hypothesis): **none**. Every row that touches a number, a rule, a window, the universe, the cost, the data, the verdict logic or the missing-data policy is marked "must remain the same: yes". If G finds a row that creates a new chance of a favourable result, REG2 is not allowed under reviewer decision Q1 and the plan stops (section 17).

### 11.3 Text corrections in the REG2 preregistration (F13)

The REG2 prereg is the attempt-1 text with exactly these declared changes; test F-8 (section 13.2) proves "nothing else changed". Line numbers refer to `PREREG` at `main` `90062d29…`.

| ID | Where in attempt-1 text | Change | Source | Class |
|---|---|---|---|---|
| C-A | new first section | States that the first E0 `2026-12-04T11:03:16Z` is **not** a valid registration start and that days after it are descriptive only (D4); `REGISTRATION_STATUS = NOT_REGISTERED_AT_E0` and `OFFICIAL_EVALUATION = NOT_AUTHORIZED` for attempt 1 | Q8-A; `RECON` §6; `ROADMAP` L133 | R |
| C-B | new paragraph | Discloses the post-E0 D_min analysis run `47433410458` (about `2026-12-04T21:56Z`, input grid ended `2026-12-03`, classified `POST-E0 HISTORICAL DESCRIPTIVE DIAGNOSTIC — NOT A FORWARD PERFORMANCE OUTCOME`, never confirmatory). It adds "no forward outcome was computed or inspected" **only if G and the owner confirm that the sentence is supported** (the Actions record shows no official run and no post-E0 snapshot run; it cannot show what a person looked at); otherwise the sentence is omitted (U6) | Q8-B; `RECON` L141; `DMIN` L41; section 3.1 | R |
| C-C | new paragraph | States that the seeded-bug harness behind the author-reported mutation counts (61 and 28) is not in the repository, cannot be rerun, and is not evidence for REG2 | Q8-C; `RECON` L41 | R |
| C-D | new section "Registration history" | Chronology of attempt 1: PR #45 (E0), PR #47, PR #48 (documentation, squash-merged), `D-E0-CHRONO-1 = OUTCOME_B`, why REG2 exists | Q8-D; `RECON`; `STATUS` L7, L12 | R |
| C-E | new paragraph | States that `D-TREND-REPORT-1` is a separate diagnostic, outside the verdict path, that never changes a verdict | Q8-E; `ROADMAP` L137 | R |
| C-F | L15, L74 | E0 is the exact `merged_at` of PR-B as returned by the GitHub API (replaces "merge instant" and "merge time of that very commit") | M4; section 10 | R |
| C-G | L72 | Replaces the stale status "eighth draft, awaiting the reviewer" by the REG2 status | M2 | R |
| C-H | L29, L74 | Replaces the delegation sentences by the explicit decision D1 (quoted with URL and time) | M3 | R |
| C-I | L75 | Replaces "the owner to confirm" by the explicit decision D3 (quoted) | M5 | R |
| C-J | L23 (the comparator-2 sentence) | The sentence is replaced by the exact description of the frozen behaviour (the eight behaviours of section 5.1: forward-fill of **every** missing open including internal gaps; the resumed-open interval carries the accumulated change; terminal carry to the end of the grid; no exit cost; no cost for a carry; comparator 2 only; the rule and comparator 1 stay strict). The first half of the old sentence is kept in meaning; the old closing sentence "This favours the benchmark: it lowers the benchmark's drawdown and can only make the Step 2 ratio harder for the rule" is **not** repeated, because it was written for the terminal case and is not established for internal gaps; the REG2 text says that the effect of the convention on the comparator-2 drawdown is not established and may go either way. D8 (proposed) is quoted. The exact replacement text is given below this table. **The code and the behaviour are not changed**; this is a correction of the description. G must confirm that the REG2 wording equals the code (U15) and that the removed closing sentence is a rationale, not a rule | M6, M10; sections 5.1, 6.3 (D8) | R |
| C-K | L3, L20, L78–83, new lines | REG2 names and hashes: evaluator, binding script, **recording runner**, REG2 workflow, blocked old workflow, `CODE_SHA256_EVAL_REG2.txt` (**three** lines); the registered-set test files; the line `D_MIN_REGISTERED=0.30`; the line `REG2_REGISTRATION_PR=<n>`; the PR-B number; file and workflow names throughout; a sentence stating that the official run keeps a snapshot of its own input and that the diagnostic replays it (section 12) | Q3; sections 7, 9, 10, 12 | R |
| C-L | new paragraph | Records the two non-blocking reading notes of the evaluator review that were deliberately not applied (a multi-line rehearsal label could carry the words `official run: True` while the status field stays `False`; `main()` is the only production path that calls the internal formatter with `official=True`) | `RECON` L43 | R |
| C-M | new section "Owner decisions" | D1 to D8 quoted word for word as in section 6.3, each with comment URL, author login and UTC time; C-A, C-H, C-I and C-J refer to this section for D4, D1, D3 and D8 | section 6; F-11 | R |

**Exact text of C-J** (wording of U15; it replaces the two comparator-2 sentences of `PREREG` L23):

```text
*Comparator 2 (raw equal-weight buy-and-hold):* the hold set is the coins that are active at the decision before the first eligible day, with equal weights at the start, no rebalancing and no later change of the set. From the first eligible day on, every missing open of a hold-set coin in the daily grid, between two observed opens as well as after its last observed open, is replaced by that coin's most recent earlier observed open (forward-fill). While opens are missing the carried value stays constant and the coin adds no return. The return of the interval that ends at the first later observed open is computed from the carried value, so the whole price change since the last observed open falls into that one interval. If a hold-set coin has no observed open on the first eligible day, the carried earlier open is its base. If no later open exists, the last observed open stays carried to the end of the loaded grid, with no further return and no exit cost; no fall towards zero is modelled. A carry has no cost. In the official run, which starts flat (`start_flat=True`, the default, which the official call does not override), the only cost of comparator 2 is the entry cost, charged once, on the first eligible day. If the hold set is not empty, a missing open never leaves comparator 2 without a return. If the hold set is empty, comparator 2 has no return on any day, so no day of a window is counted. This convention applies to comparator 2 only. Its effect on the drawdown of comparator 2, and through it on Step 2, is not established and may go either way.
```

The conditions (a), (b), (c) of `PREREG` L3 and every rule of §§1–7 outside the lines above are copied unchanged.

---

## 12. Missing-day diagnostic design (`D-TREND-REPORT-1`) — exact-input design

### 12.1 Purpose, boundary and the design decision

**Why.** The owner's rule D3 requires the final report to list "cause, source and asset of every uncounted day". The frozen evaluator reports **counts by cause only** (`ROADMAP` L137; `EVAL` L224 `window()` returns `thin_days`, `unpriced_days`, `unpriced_days_comp1`, `comparator2_missing_days`). A per-day listing therefore needs a separate tool.

**The problem revision 1 left open (finding "diagnostic data identity").** Revision 1 let the diagnostic load the data again. That cannot meet D3: public exchange data can differ between two retrievals (R-REPRO), the frozen loader keeps no raw response (`V1` L115–152), and a per-coin hash printed by the official report only lets a reader *notice* a difference, not repair it. A per-day listing built on a different input explains a different dataset. **This revision therefore requires that the diagnostic use the exact input of the one official run, and that this input is recorded during that run, never fetched later.**

**Boundary (reviewer decision Q8-E).** The diagnostic itself (F17, F20) is outside the official evaluator and the verdict path. It cannot change a verdict, it is not part of the registered set (section 7.2), and its hash is quoted in its own run record only. It is written by C and reviewed by G (`ROADMAP` L137). The *recording* that makes the same-input guarantee possible is **not** outside the official path; it is a separate, small, output-only component F21 inside the registered set (class O, 11.1 row 29). Both parts are stated openly because a design that claimed "diagnostic-only" and also "same input" would be saying something that cannot be true.

**Options considered.**

| Option | What it does | Result |
|---|---|---|
| A | The diagnostic downloads the data again and compares per-coin hashes | **Rejected.** Not the same input; a hash mismatch cannot be repaired; D3 would depend on the exchange returning the same bytes twice |
| B | Put the recording inside the evaluator F1 | **Rejected.** F1 would stop being a byte copy with identity substitutions; the reverse-substitution proof F-2 would no longer show "nothing else changed" |
| C | A small runner F21 starts the unchanged evaluator, wraps the frozen loader call with a transparent recorder, and writes a snapshot of every response; the diagnostic **replays** that snapshot offline | **Chosen** (12.3) |
| D | A workflow step downloads the data first and the evaluator then reads files | **Rejected.** It changes how the official input is obtained and needs a different loader contract; more change in the official path than C |
| E | Capture the traffic below the Python code (a TLS-intercepting proxy in the runner) | **Not pursued.** An extra moving part in the official path, and it records encrypted-layer artefacts instead of the exact text the loader consumed |

### 12.2 Output contract

| Item | Content |
|---|---|
| Banner | `DIAGNOSTIC ONLY — NOT THE OFFICIAL RESULT — CANNOT CHANGE A VERDICT` on the first line of the report and in the JSON |
| Input identity block | official run id and attempt; workflow ref; `GITHUB_SHA`; `GITHUB_WORKFLOW_SHA`; step; `E0` and `END`; SHA-256 of `manifest.json`, of `raw_responses.jsonl`, of the official JSON and Markdown report; number of recorded loader calls (ok / error); the statement `INPUT = RECORDED SNAPSHOT OF THE OFFICIAL RUN (no data was downloaded by the diagnostic)` |
| Per uncounted day | UTC date of `t[j]`; series affected (rule, comparator 1, comparator 2); cause code; asset or assets; the open time that is missing (`t[j]` or `t[j+1]`); evidence in dates only (last observed bar of that coin, neighbouring bars, whether the bar was dropped by the close-time rule); **source**: the snapshot pages that cover the missing date and the page where that coin's data ends (sequence number, URL, host, UTC retrieval time, SHA-256 of the response) |
| Per coin | loader status and reason; `missing_days`; bars; last bar date; per-coin data hash (`data_hash_v1`, as the loader notes carry); number of early-close bars dropped and whether their opens were retained |
| Comparator-2 events | every event of the benchmark convention of D8 (codes below), **even when the day stays counted**: coin, dates, number of carried days; **no price, no ratio** |
| Source record | for every request of the loader: sequence number, URL, host, UTC retrieval time, outcome, byte count, SHA-256 of the response text; failures and retries as events |
| Reconciliation block | the checks of 12.5, each `PASS` or `FAIL`; the report carries a listing only if every check passes |
| **Never** | any return, equity value, drawdown, ratio, bootstrap statistic, price, or verdict word other than the one the official report already carries (none is printed) |

Cause and event codes (taxonomy to be reviewed by G, U7; each code is derived from data structures that the frozen code already provides). "Counted cause" codes can make a day uncounted; "informational" codes never change a count.

| Code | Kind | Meaning | Derivation |
|---|---|---|---|
| `THIN` | counted cause | Fewer than `MIN_ACTIVE` (3) active coins at the decision, or no member | `res['thin'][j]`; counts of members and active coins from the frozen grid (`V.grid`, `V1` L207) |
| `UNPRICED_RULE` / `UNPRICED_COMP1` | counted cause | A coin with positive held weight has no valid open at `j` or `j+1` | `res['unpriced'][j]`, `res['unpriced_comp1'][j]`; the coins are those with held weight above `EPS` whose open is `NaN` in the grid |
| `OPEN_ABSENT_GAP` | detail of the two codes above | The missing open lies between two observed bars of that coin | open time between the coin's first and last bar and absent from `d['t']` and `d['open_only']` |
| `OPEN_ABSENT_AFTER_LAST_BAR` | detail of the two codes above | The missing open is after the coin's last observed bar (stale, delisted, or data ended) | open time later than `d['t'][-1]` |
| `COMP2_NOT_FINITE` | counted cause | The comparator-2 return of that day is not finite. **Reachable only if the hold set is empty (`k = 0`)**, because with `k > 0` the forward-fill makes `Rh` finite on every window day (5.1, behaviour 8) | `~isfinite(Rh[j])` inside the window |
| `COMP2_CARRY_INTERNAL` | informational | An **internal gap** of a hold-set coin was forward-filled: coin, last observed open date, resumed open date, number of carried open dates | position of `NaN` in `O` between two observed opens, replaced by `_ffill` |
| `COMP2_RESUMED_OPEN` | informational | The interval that ends at the resumed open carries the whole change since the last observed open: coin, the date of the day `j` whose open `j+1` is the resumed open, the number of days the change accumulated over (dates and a count only) | first finite `O` after a carried run |
| `COMP2_CARRY_TERMINAL` | informational | No later open exists: the last open is carried to the end of the grid: coin, last observed open date, number of window days after it | position of `NaN` in `O` after the coin's last observed open |
| `COMP2_BASE_CARRIED` | informational | A hold-set coin has no observed open at the first eligible day itself, so the carried earlier open is the base: coin, first eligible day, date of the carried open | `NaN` in `O[first]` for a coin of the hold set |
| `EARLY_CLOSE_DROPPED` | informational | A bar was removed from the indicators by the close-time rule; its open is retained for profit and loss | `d['early_close_dropped']`, `d['open_only']` |

### 12.3 How it works — same-input architecture

#### 12.3.1 The flow

1. **Official run (Gate 8).** The REG2 workflow F7 runs its unchanged guards and tests and then the step named `Official evaluation`, whose command starts the **runner F21** with exactly the arguments the frozen workflow gives the evaluator (the positional `step2` or `step3`, `--window …`, `--e0-file specs/trend-setup/E0_REG2.txt`, `--d-min-file specs/trend-setup/D_MIN_REG2.txt`, `--out …`; no new parameter).
2. **Recording.** Inside that process F21 replaces the module attribute `trendsetup_v1.load_universe_v1` by a wrapper before it calls the evaluator's `main` (the evaluator reads the attribute at call time, `EVAL` L444). The wrapper calls the frozen loader with the same arguments and gives it, as `http_get`, a recorder around the frozen `trendsetup.default_http_get`. Every request the loader makes — including retries and the fallback host — goes through the recorder, which appends one record to `raw_responses.jsonl`. (The recorder must be passed as an argument: patching `trendsetup.default_http_get` itself would not work, because the loader binds its default at definition time.)
3. **Unchanged evaluation.** The evaluator computes and writes its official outputs exactly as the frozen code does.
4. **Seal.** When `main` has returned or raised, F21 writes `manifest.json` and `SHA256SUMS` into its own directory `eval_reg2_snapshot_out/`, reads (never writes) the evaluator's two output files only to hash them, prints one line with the manifest hash to **stderr**, and finishes with the evaluator's exit status. If a verdict exists but the snapshot is incomplete it exits **3** (12.4).
5. **Two artifacts.** F7 uploads `trend-eval-reg2-official-<step>-a<run_attempt>` and `trend-eval-reg2-snapshot-<step>-a<run_attempt>` with `if: always()` and prints the manifest hash, the hashes of the verdict files and the ids and digests of both artifacts to the job log and the step summary. The official verdict stands as produced.
6. **Diagnostic (later, separate).** After the official run has finished, and only if its `Official evaluation` step ended with exit status 0 and the attempt concluded `success`, the owner dispatches F20 with the id and attempt of that run only (F24 reads the manifest hash from the job log itself; nobody types it). F20 has `contents: read` and `actions: read` only; its script F24 checks through the API, under the F24 rules of section 7, that the attempt belongs to `run-trend-eval-reg2.yml` on `main`, was a `workflow_dispatch` and is `completed` with `success`, downloads the two artifacts **by the ids printed in that attempt's log** and checks each zip against the API artifact `digest`; F20 then starts F17 with `--expect-manifest-sha256` set to the logged manifest hash.
7. **Replay.** F17 first verifies `SHA256SUMS`, the manifest and the hashes of the official output files. It then calls the **frozen** `load_universe_v1` with a **replay** `http_get` that serves the recorded responses in call order (a no-op `sleep`): the URL of every replayed request must equal the URL of the next recorded request, and at the end every record must have been used. It checks that the replayed loader notes and per-coin `data_hash_v1` equal the Data table of the official report; it runs the frozen `paper_track` and `window()` on the replayed universe and checks that its counts equal the official JSON. **Only if every check passes** does it print the listing (12.5). Recorded failures are replayed too: an error record re-raises an exception of the recorded name and family (`OSError`/`URLError` family or `ValueError` family) with the recorded message, so the frozen `_page` loop produces the same retries, the same host fallback and the same note text.
8. **No fallback.** If anything does not reconcile, F17 prints `NOT RECONCILED`, exits non-zero and prints **no listing**. It never downloads anything.

#### 12.3.2 Why it cannot change the verdict

| # | Argument | What backs it |
|---|---|---|
| 1 | The evaluator that computes the verdict is the frozen code: F1 is a byte copy with declared identity substitutions only; it contains no recording code | F-2 (reverse substitution reproduces the frozen bytes); `CODE_SHA256_EVAL_REG2.txt` |
| 2 | Before `main` runs, the runner changes exactly one thing in the process: one module attribute. The wrapper passes the **same arguments** to the frozen loader and returns the **very objects** the loader returned | RUN-3, RUN-4; G's reading of F21 |
| 3 | The recorder returns exactly the text the frozen `default_http_get` returned, or re-raises exactly the exception it raised (same type, same arguments, same message); it adds no retry, no sleep, no cache, no host change, no extra request | RUN-3 |
| 4 | A failure of the recorder's own bookkeeping (disk error) is caught inside the recorder: it sets an "incomplete" flag and never raises into the loader; the loader's result is unaffected, and the runner exits 3 at the end | RUN-10 |
| 5 | The runner does not read results to decide anything: it reads the evaluator's output files only after `main` has finished, only to hash them; it writes only into its own directory; it calls no verdict function, no `paper_track`, no `window()` | RUN-6, RUN-7 (AST scan and write-boundary test) |
| 6 | Arguments, environment variables and the clock are untouched: `sys.argv` goes to `main` unchanged; the official-context check of `EVAL` L70 reads the same environment; the `now` guard of `EVAL` L442 runs inside `main` as before | RUN-1, RUN-5 |
| 7 | Evaluator-direct and evaluator-via-runner produce byte-identical output files, stdout and exit status, for success, for every loader failure mode, and for the uncaught `ValueError` of M12 | RUN-1, RUN-2 |
| 8 | The diagnostic runs later, in a separate workflow, with read-only permissions (no `actions: write`: it cannot alter or delete the official artifacts), writes only into its own directory, and no registered file reads its output | F20 permissions; D-20; F-14 |

**Residual risk, stated.** Arguments 2 to 7 hold only if F21 is as small and as transparent as specified and if the tests are not blind to a mistake of their author (R-AUTHOR). A bug in the runner could in principle alter the official path. The controls are: the code boundary is exhaustive and short (F21 spec); G reads every line and runs the differential tests itself (13.3 item 9); the runner is inside the registered set, so it cannot change after registration; a crash before `main` leaves no verdict (fail closed). This residual risk is **new** relative to attempt 1 and is registered as R-RUNNER. It is the price of a same-input guarantee; the owner and G decide whether to pay it (U13).

#### 12.3.3 Exact files and code boundary

| File | Role | In registered set | Class |
|---|---|---|---|
| F1 `evaluate_trend_steps_reg2.py` | Evaluator, identity-only copy; **no recording code** | yes | I |
| F21 `run_official_reg2.py` | Recording runner; code boundary exhaustively listed in the F21 spec (7.3) | **yes** (line 3 of `CODE_SHA256_EVAL_REG2.txt`) | **O** |
| F22 `test_run_official_reg2.py` | Differential and transparency tests of F21 | yes | — |
| F23 `test_frozen_data_behaviour_reg2.py` | Characterisation tests of frozen loader and comparator-2 behaviour | yes | — |
| F7 `run-trend-eval-reg2.yml` | Starts F21, uploads the two artifacts | yes | R |
| F17 `diagnose_uncounted_days_reg2.py` | Replay and listing; no network | no | D |
| F18 `test_diagnose_uncounted_days_reg2.py` | Tests of F17 | no | D |
| F19 `CODE_SHA256_DIAG_REG2.txt` | Hashes of F17 and F24 for the run record | no | D |
| F20 `run-trend-diagnostic-reg2.yml` | `workflow_dispatch`; downloads the artifacts of one official run | no | D |

**Code boundary of F21 in one sentence:** it may import the frozen modules, set one module attribute, call `main` with the unchanged `sys.argv`, record what the recorder sees, write its own snapshot directory, hash two files it did not write, print one hash, and return the evaluator's exit status; it may do nothing else (full list in the F21 spec).

#### 12.3.4 Differential and replay tests

The tests are specified in section 13: RUN-1 to RUN-10 (13.4A: evaluator-direct against evaluator-via-runner, recorder transparency, write boundary, AST scan, recording-failure handling), D-12 to D-25 (13.6: no network, tampering, replay strictness, reconciliation, and the download checks of F24), DI-1 to DI-10 and CMP-1 to CMP-8 (13.2A, 13.2B: frozen behaviour that the replay relies on). They are synthetic and written by the author of the code (R-AUTHOR); G reviews them and runs the differential test with its own loader fixture (13.3 item 9).

#### 12.3.5 Hashes that are pinned

| What | Where it is recorded |
|---|---|
| F1, F5, **F21** (three lines) | `CODE_SHA256_EVAL_REG2.txt` (F2), prereg §10; checked by `sha256sum -c` in F7; byte identity with the PR-B merge commit checked by binding check 8 (`git diff --quiet`) |
| F22, F23 and the other registered-set files | compared byte for byte with the PR-B merge commit by binding check 8; `REG2_BINDING.txt` holds no file hash of them |
| F7 and the blocked old workflow F9 | prereg §10; binding check 8 |
| Snapshot schema string `reg2-snapshot-1` | inside F21 (hence pinned by its hash) and inside F17 (checked on read) |
| Per official run: SHA-256 of `manifest.json`, of `raw_responses.jsonl`, and of the evaluator's two output files | printed by F21 in the job log, written by F7 to the step summary, copied into the Gate 8 documentation record by C and checked there by G; F20 takes the manifest hash from the official job log and passes it to F17 as the **required** argument `--expect-manifest-sha256`; without it F17 prints `NOT RECONCILED` and no listing |
| F17, F19, F20, F24 | the diagnostic run record only (not the registered set) |

#### 12.3.6 What G checks (reviewer checks)

Reads F21 line by line against the code boundary; runs F22 and F23 on the exact head; writes its own loader fixture and compares evaluator-direct with evaluator-via-runner byte for byte (success, loader failure, M12 case); confirms that F1 differs from the frozen evaluator only by the declared substitutions (F-2); confirms that F7 passes the arguments unchanged and uploads both artifacts with `if: always()`; confirms that `CODE_SHA256_EVAL_REG2.txt` has three lines and that F21–F23 are in the registered set; confirms F17's network checks of D-12 and that F20 has read-only permissions; reads F24 line by line and runs D-21 to D-25; replays a synthetic snapshot through F17 and breaks it on purpose (tamper, missing record, extra record) to see `NOT RECONCILED`; and, after the first real official run only, checks the measured snapshot size and the retention decision (U14).

#### 12.3.7 Classification and what is not claimed

- F1 stays class **I** (identity only). F21 is class **O**, not **I** and not **D**: new code in the official path whose purpose is to add a side record. F17–F20 and F24 are class **D**.
- **D3 is not claimed to be guaranteed by this plan.** It becomes achievable only if (i) G accepts the F21 design and its implementation, (ii) the owner accepts class O in the official path (U13), (iii) the first official run completes with a complete snapshot, (iv) the snapshot artifact is retained or archived as long as the report needs it (U14), and (v) the replay reconciles. Cases in which D3 **cannot** be met for a run: the run stopped before the loader finished (then there is no uncounted-day listing to give, only the failure), a snapshot that is incomplete (exit 3), an expired artifact that was not archived, a replay that does not reconcile. None of these is repaired by a re-download.
- Not claimed: that exchange data would be identical on a second retrieval; that the tests are independent evidence; that class O is risk-free (R-RUNNER).

### 12.4 Snapshot content and source recording

`eval_reg2_snapshot_out/` (schema `reg2-snapshot-1`) holds:

| File | Content |
|---|---|
| `raw_responses.jsonl` | One JSON object per call of the recorder, in call order: sequence number, URL, host, UTC time of request and of completion, outcome (`ok` or `error`), byte count and SHA-256 of the response text, the **full response text** (ok) or the exception name, its base-class family and its message (error). Append-only: each record is written when the call finishes |
| `manifest.json` | schema, runner version `run-official-reg2-1`, `GITHUB_RUN_ID`, `GITHUB_RUN_ATTEMPT`, `GITHUB_SHA`, `GITHUB_REF`, `GITHUB_WORKFLOW_REF`, `GITHUB_WORKFLOW_SHA`, `GITHUB_REPOSITORY`, `GITHUB_EVENT_NAME`, for each imported module its file name, `code_sha256` and `code_git_blob_sha`, the Python and NumPy versions, UTC start and end, the arguments of each loader call (`end_ms`, the symbol list), counts of calls (ok / error), SHA-256 of `raw_responses.jsonl`, SHA-256 and byte length of the evaluator's two output files, the evaluator's exit status |
| `SHA256SUMS` | hashes of the two files above |

What is **not** recorded: HTTP headers and status codes (the frozen `default_http_get` returns only the decoded text), TLS details, anything the loader does not consume. This is enough for the replay because the loader consumes only that text and the exception raised. The snapshot contains only public market data and non-secret run identifiers; no token is used by the loader.

**Completeness rule.** A snapshot is complete only if the manifest exists, its call count equals the number of lines of `raw_responses.jsonl`, and `SHA256SUMS` verifies. If the verdict files exist but the snapshot is not complete, the runner exits 3 after leaving the verdict files untouched: the verdict stands as produced, D3 cannot be met for that run, and whether an unchanged re-run is allowed is U5 and U14 — never worked around by downloading again.

**Source of an uncounted day.** The "source" of the D3 listing is the set of recorded pages that cover the missing date for that coin (sequence number, URL, host, retrieval time, SHA-256), plus any error records for that coin. It is therefore the exact response the official run received, not a later one. It does **not** make exchange data reproducible (R-REPRO): the snapshot proves what the official run received, nothing more.

**Size and retention.** Not measured: no market data was fetched for this plan. The estimate in the F21 spec is an estimate; the first official run measures it. Artifact retention is 90 days; U14 decides whether the snapshot is copied into the documentation record (Gate 8).

### 12.5 Reconciliation

The listing is printed only if **all** checks pass. Any failure prints `NOT RECONCILED`, names the failed check, exits non-zero, and prints no listing. A failure never changes the verdict: the verdict is the official one. A failure is a finding for the final report and for G.

| # | Check | Rule |
|---|---|---|
| 0 | Run and code identity | F17 requires `--trusted-identity <file>`, written by F24; F17 itself makes no request. The file holds the values F24 verified: run id, attempt, workflow id and path, numeric repository and head repository ids, branch, event, `head_sha`, status, conclusion, job id and step number; for each artifact its id, name and `digest`; from the record block `GITHUB_WORKFLOW_SHA`, the artifact ids and digests and the manifest hash; the Git blob SHA of each of the four code files and of F7 at `head_sha` and at the trust root, the blob SHA of F7 at `GITHUB_WORKFLOW_SHA`, and the registered SHA-256 values that F24 read at the trust root. Required: `GITHUB_SHA` of the manifest equals `head_sha`; `GITHUB_WORKFLOW_SHA` of the manifest equals the logged value; `GITHUB_SHA` and `GITHUB_WORKFLOW_SHA` are not compared with each other. The Git blob of F7 at `GITHUB_WORKFLOW_SHA` and at `head_sha` must each equal its blob at the trust root of F24 rule 8. Code is identified by two chains that are never compared with each other: Git blob SHA (40 hex): contents API at `head_sha` = contents API at the trust root = blob SHA of the bytes F17 imports = manifest `code_git_blob_sha`; SHA-256 (64 hex): SHA-256 of the same bytes = manifest `code_sha256` = the registered value in the hash file at the trust root. Every stored hash carries its algorithm name; comparing two different names is the error `hash type mismatch`. Files: `trendsetup.py`, `trendsetup_v1.py`, F1, F21. Anything missing or unequal: `NOT RECONCILED` |
| 1 | Snapshot integrity | `SHA256SUMS`, manifest, call count and the hashes of the official output files all verify; `--expect-manifest-sha256` is required and equals the SHA-256 of `manifest.json`; there is no unchecked mode |
| 2 | Replay strictness | every replayed request equals the next recorded request (URL), none is missing, and every record is used |
| 3 | Loader result | the replayed loader notes equal, cell by cell, the rows of the `## Data` table of `eval_<step>.md` (`_render_report`, `EVAL` L376–378), whose header is exactly `symbol, status, bars, missing, early-close dropped, last, sha256 (v1 data hash, full)`; the sixth cell is `last`, or `reason` for a note without `last`; exactly seven cells per row and one row per universe symbol; in an official artifact every status is `OK` (the evaluator refuses an incomplete universe before it writes a report), so an `EXCLUDED` row fails the check |
| 4 | Totals by series | the number of listed `THIN`, `UNPRICED_RULE`, `UNPRICED_COMP1` and `COMP2_NOT_FINITE` days equals `thin_days`, `unpriced_days`, `unpriced_days_comp1`, `comparator2_missing_days` of the diagnostic's own `window()` **and** equals the keys `thin_days`, `unpriced_days_rule`, `unpriced_days_comp1`, `comparator2_missing_days` of the official JSON (`_common`, `EVAL` L232–236), whose `counted_days` and `calendar_days` equal `n_counted` and `L`; a missing key or a value that is not a non-negative integer is a failed check, never a traceback |
| 5 | Counted days | `n_counted = L − (number of distinct uncounted days)` |
| 6 | Window length | `L` equals `(END date − E0 date) − 1` (section 10.5, row 8) |
| 7 | Informational events | informational codes never change a count; a hold-set coin with a carry event is in the hold set |
The official report holds counts only. Which day and which asset the listing names is therefore not compared with any official output; it rests on the identical input (checks 0 to 3) and the identical frozen code.

### 12.6 When it may run

1. **Never before the window has closed and the official evaluation of the same step has finished and produced its artifacts.** This is mechanical: F20 needs the id and attempt of a completed official run. Running earlier would be peeking (`PREREG` L52–54) even though no return is printed.
2. **It must be merged (PR-D) before the first possible official evaluation** (section 8.1), so that it is reviewed and the final report is not blocked by writing a tool afterwards. Merging it does not run it. (The recording runner F21 is merged earlier, in PR-A, because it is in the registered set.)
3. Its CI is **synthetic only**: fake recorded snapshots, no network, no market data (section 13.6). A rehearsal on real data of a **past** window is not proposed; if G and O want one it needs their explicit approval because it is a research workflow run during the quiet period (U7).
4. One report per official run id and attempt. A re-run of the official evaluation (U5) has its own snapshot and its own diagnostic.

### 12.7 What the diagnostic must never do

Print any return, equity value, drawdown, ratio, bootstrap statistic or price; write to any registered file, to the official output directory or to the snapshot directory; call the evaluator's verdict functions in a way that changes their result; **fetch or download anything** (OS isolation and the guard of F17's inputs row; its own source imports no network module but `socket` for these checks); replace a failed replay by a fresh download; use a host; be started by `push` or `schedule`; be required for, or consulted by, the official evaluation; read or print a secret.

---

## 13. Test matrix

### 13.1 Principles

1. **Every test below is written by the author of the code (C) and is synthetic.** A pass is evidence that the code does what its author intended on the author's examples. It is **not** independent evidence and it is **not** a review (section 13.3 lists what G does independently). Reports and pull-request text must say this.
2. **No test touches the network or market data.** The binding tests use a fake GitHub transport and a temporary git repository; the runner tests use a fake loader and a fake `default_http_get`; the diagnostic tests use a recorded synthetic snapshot and a replay `http_get` (section 12.3).
3. **Stage rule — no silent skips.** Some tests need files that exist only after a later pull request (the REG2 prereg after PR-B, `E0_REG2.txt` and `REG2_BINDING.txt` after PR-C). `test_reg2_registration.py` computes the current stage from the files that exist (A, B or C), takes from git (`fetch-depth: 0`) a stage floor — the highest stage whose files are present in the tree of any **merge commit on the first-parent history of `origin/main`** — fails if the computed stage is below the floor or if that history cannot be read, and asserts that the stages are monotonic (whether a merge was approved cannot be known offline: an unapproved merge is never an approved stage; this test does not detect it while its files remain, Gate 0 does (14.1A rule 3, S-1) and the procedure stops there; if its files are later removed, the floor stays raised and this test fails) (no `E0_REG2.txt` without the REG2 prereg; no prereg without `D_MIN_REG2.txt`; none of F13–F16 at stage A). A stage-dependent test is skipped only through that stage value, and **the expected set of skipped tests for each stage is hard-coded and asserted** (test F-15), so a test cannot be skipped by accident or by deleting a file. The CI log prints the stage and the skipped list.
4. A workflow step is never made conditional with `if: hashFiles(...)` to implement the stage rule, because a skipped step reports Success (section 3.3); the stage logic lives inside the tests.
5. **Mutation checks are author-run and author-reported.** Before PR-A is reviewed, C runs the mutations listed in 13.2 to 13.6 once and records, for each, that the named test fails. The count is the author's; it is not independent (limit stated in section 15, R-AUTHOR).
6. **Characterisation tests (DI and CMP, 13.2A and 13.2B) are written to pass on the frozen code as it is.** They never expect a change of behaviour. A failing characterisation test is a finding about the frozen code or about the test, never a reason to edit a frozen file.
7. **No new test may be added to a frozen test file.** New tests live in the REG2 files F4, F6, F18, F22, F23.

### 13.2 Identity and registration tests (`test_reg2_registration.py`, stage as marked)

| ID | Test | Stage | Mutation that must fail it |
|---|---|---|---|
| F-1 | Every frozen file of section 5.2 (the 13 files) and the attempt-1 inputs (`E0.txt`, `D_MIN.txt`, `PREREG_TREND_STEPS_v1.md`, `CODE_SHA256.txt`, `CODE_SHA256_V1.txt`, `CODE_SHA256_EVAL.txt` (the three of the official path; `CODE_SHA256_LONGHISTORY.txt`, `_SHORTSIDE`, `_STRATEGY` and `_STRATEGY_V2` pin other research lines that the official run neither reads nor imports, so they are not pinned in this registered test, which could not be updated after registration; a change to them before the official run is still an undeclared change in P, S-1; the new `CODE_SHA256_EVAL_REG2.txt` is covered by F-5), `RUN_REQUEST_V1.txt`) have the hashes recorded at baseline `90062d29…` (hard-coded; list in Appendix E), **except** the declared edit F9 and, only if U9 is approved, F10 (if U9 is not approved, F-1 pins `run-trend-setup-v1.yml` to SHA-256 `c05f48f4…`) | A | change one byte of any frozen file |
| F-2 | **Reverse substitution:** applying the reverse of the declared substitution map to `evaluate_trend_steps_reg2.py` gives bytes whose SHA-256 is `d2a024f0…`; **forward substitution** of the frozen file gives F1 byte for byte; the map has exactly the declared rules with the declared counts (`E0.txt` 8, `D_MIN.txt` 6, prereg name 2, workflow name 4, hash-file name 2, evaluator file name 5, version 1) and `REHEARSAL_*` names untouched | A | add a rule; drop a rule; change one constant in F1 |
| F-3 | Forward substitution of `TESTS` gives `test_evaluate_trend_steps_reg2.py` byte for byte (declared counts as in 7.3 F3) | A | edit one assertion in F3 |
| F-4 | The F3 suite has exactly the 70 test names of `TESTS` and at stage A exactly the two hard-coded stage-A ids are not run and the other 68 pass; at stages B and C all 70 pass against the REG2 evaluator; no other test is removed or skipped | A | delete a test; add `skip` |
| F-5 | `CODE_SHA256_EVAL_REG2.txt` has exactly **three** lines, in this order: F1 `evaluate_trend_steps_reg2.py`, F5 `verify_reg2_binding.py`, F21 `run_official_reg2.py`; each hash equals the SHA-256 of the file it names; `sha256sum -c` passes | A | change a hash; drop the third line |
| F-6 | No REG2 file reads an attempt-1 input: none of `specs/trend-setup/E0.txt`, `specs/trend-setup/D_MIN.txt`, `PREREG_TREND_STEPS_v1.md`, `CODE_SHA256_EVAL.txt`, `evaluate_trend_steps.py` appears in F1, F5, F7, F8, F13, F21 or F25 except inside an explicit allow-list (the blocked-old-workflow hash line and the registration-history text) | A, B | add one reference |
| F-7 | The constants of the REG2 evaluator equal the hard-coded expected values: `COVERAGE_MIN = 1.0`, `RATIO_MAX = 0.6`, `BLOCK = 30`, `N_BOOT = 10000`, `SEED = 20261201`, percentiles 5 and 95, `REQUIRED_NUMPY = "2.5.3"`; V0 `C_SIDE = 0.0008`, `MIN_ACTIVE = 3`, universe of 26 (defence in depth beside F-2) | A | change one constant |
| F-8 | The REG2 prereg differs from the attempt-1 prereg only inside the allow-listed hunks C-A to C-M (the hunk list is in the test file and is read by G) | B | change a number outside a hunk |
| F-9 | `D_MIN_REG2.txt` has exactly one line `D_MIN=0.30`; it equals `D_MIN_REGISTERED=` in the REG2 prereg and the constant 0.30 | B | write 0.35 |
| F-10 | Every hash named in the REG2 prereg §10 equals the real file hash (evaluator REG2, binding script, recording runner, REG2 workflow, blocked old workflow, V1, V0, `CODE_SHA256_EVAL_REG2.txt`) and every registered-set hash appears in the prereg | B | change one file after hashing |
| F-11 | `REG2_REGISTRATION_PR=<n>` occurs exactly once; the prereg quotes D1 to D8 **word for word** as in section 6.3, each with a comment URL of the form `https://github.com/aminshahsaheb/btc-signal-lab/pull/<n>#issuecomment-<id>`, the author login and a UTC time; the quoted text equals the 6.3 wording | B | edit a word |
| F-12 | Before stage C no file `E0_REG2.txt` or `REG2_BINDING.txt` exists; the prereg contains no `E0=` or window-end line other than the attempt-1 historical values quoted in the history section | A, B | add an `E0=` line |
| F-13 | `CODE_SHA256_V1.txt` is unchanged and its two hashes equal the strategy hashes of D6 (full 64-hex values in Appendix E) | A | change a strategy byte |
| F-14 | Every REG2 workflow that runs REG2 code (F7, F8, and the diagnostic workflow F20 when present) pins `numpy==2.5.3` and runs Python as `python -I -B`; F25 runs no REG2 code, installs no package and also uses `python -I -B` | A | change the pin |
| F-15 | The stage is computed correctly and monotonic; the set of skipped tests equals the hard-coded set for that stage | A, B, C | delete every file of the latest stage (must fail); in a temporary repository add a later-stage file and delete it again inside one branch before the merge (the floor must not rise); delete one stage file; skip a test |
| F-16 | The inventory and documentation checks of `scripts/check_all.sh` pass (the inventory lists every file, including the new ones) | A, B, C | omit a row |
| F-17 | The registered set used by the binding script (a constant list in F5, also named in the prereg §10) equals the list of section 7.2 — F1–F7, F9, F13, F14, **F21, F22, F23**, `CODE_SHA256_V1.txt`, `trendsetup_v1.py`, `trendsetup.py` — and contains **none** of F17–F20 and F24; F15 and F16 are checked by their own rules | A, B | drop F21 from the list; add F17 |
| F-18 | At stage C: `E0=` of `E0_REG2.txt` equals `MERGED_AT` of `REG2_BINDING.txt`; the three ends equal `expected_ends(E0)`; `E0` is later than the attempt-1 E0 | C | move one end by one day; set `E0` one second off |

### 13.2A Data-integrity tests (frozen loader behaviour; `test_frozen_data_behaviour_reg2.py`, F23, stage A)

Revision 1 of this plan did not map the data-integrity cases to tests. This table states, for every required case, what the **frozen** code does (author-run synthetic experiments on 2026-12-12 with `python3 -I -B`, no network, no market data), which **existing** frozen test covers it (file and line), and which **new** REG2 test is added. No expected behaviour here is a change: each new test passes on the frozen code as it is (13.1, principle 6). "Coin excluded" means: `load_universe_v1` lists the coin as `EXCLUDED` with the reason, `require_full_universe` raises `UniverseError` (`EVAL` L88–95), and `main` stops with that text, without a verdict (`EVAL` L444–448).

| ID | Case | Frozen behaviour | Existing frozen test | New REG2 test and expectation |
|---|---|---|---|---|
| DI-1 | **Duplicate candle** (the same open time twice) | `validate_rows` (`V0` L67–82): `dt = 0 < DAY_MS` → `DataError` "duplicate, unordered or non-daily timestamps"; coin excluded | none | `DI.test_duplicate_candle_is_a_data_error_and_the_coin_is_excluded` |
| DI-2 | **Unordered candles** (a later open time precedes an earlier one) | the same `DataError` (`dt < 0`); coin excluded | none | `DI.test_unordered_candles_are_a_data_error_and_the_coin_is_excluded` |
| DI-3 | **Timestamp off the UTC day boundary** | (a) a bar that passes the close-time rule but whose open time is not a multiple of one day (open and close shifted consistently): `t % DAY_MS != 0` → `DataError`; coin excluded. (b) only the open shifted while the close time stays: `split_early_close` treats the bar as early-closed and drops it, and an off-boundary open is not retained, so the day is a **missing day** (tolerated up to 5 per coin, DI-10) | (b) in part: `CloseTime.test_a_dropped_bar_with_an_unusable_open_stays_unpriced` (`test_trendsetup_v1.py` L607–614, the off-boundary open) | (a) `DI.test_off_boundary_kept_bar_is_a_data_error`; (b) `DI.test_off_boundary_open_with_an_ordinary_close_leaves_a_missing_day` |
| DI-4 | **Invalid open** of a kept bar (non-numeric string, `None`, empty string) | `float()` raises → `DataError` "malformed row"; coin excluded | none | `DI.test_non_numeric_open_of_a_kept_bar_is_a_data_error` (one subtest per value) |
| DI-5 | **Zero or negative open** of a kept bar (and zero or negative high, low, close) | `DataError` "non-positive or non-finite price"; coin excluded | none for kept bars (L607–614 covers dropped bars only) | `DI.test_zero_or_negative_price_of_a_kept_bar_is_a_data_error` |
| DI-6 | **NaN or infinite price** (`nan`, `inf`, `-inf`, as numbers and as strings) in open, high, low or close of a kept bar | the same `DataError`; coin excluded | none (`test_trendsetup.py` L266 `test_malformed_rows_rejected` covers an inconsistent OHLC bar only) | `DI.test_nan_or_infinite_price_of_a_kept_bar_is_a_data_error` |
| DI-7 | **Malformed close time** (non-numeric string; field missing) | `split_early_close` raises `DataError`; coin excluded | **`CloseTime.test_malformed_close_time_is_a_data_error`, `test_trendsetup_v1.py` L537–546** | none added: mapped to the existing test |
| DI-8 | **Invalid open of a retained early-close bar** (bar dropped from the indicators, its open retained for profit and loss) | only a finite positive open at a UTC day boundary is retained; anything else stays unpriced (no exception) | **`test_a_dropped_bar_with_an_unusable_open_stays_unpriced`, `test_trendsetup_v1.py` L607–614**: `nan`, `0`, `−3`, off-boundary open, a time that is also a kept bar | `DI.test_a_retained_open_that_is_infinite_or_not_a_number_stays_unpriced`: `inf`, `-inf`, `"inf"`, `"abc"`, `None`, `""` are **not** retained and raise nothing (author-run experiment, 2026-12-13) |
| DI-9 | **Non-numeric, `None` or missing open-time field** in a page row (finding **M12**) | `int(r[0])` sits outside the `try` of `validate_rows` (`V1` L122–123) and raises an uncaught `ValueError` or `TypeError` out of `load_universe_v1` (which catches only `DataError`, L141); the evaluator aborts with a traceback and **no verdict and no output file** (fail closed) | none | `DI.test_a_non_numeric_open_time_aborts_without_a_verdict_and_is_not_caught`: documents the behaviour, asserts the exception propagates and that no output file is written; the runner side is RUN-2 |
| DI-10 | **More than `MAX_MISSING_DAYS` (5) missing days** of a coin | `load_universe_v1` (`V1` L144–146) lists the coin as `EXCLUDED` with reason `missing_days=N`; exactly 5 is tolerated and the coin loads | none for the V1 loader (`test_trendsetup.py` L273 covers a host failure; `TESTS` L711 builds the note by hand) | `DI.test_more_than_five_missing_days_exclude_the_coin_and_exactly_five_do_not` |

**What the table shows for the verdict.** Every data-integrity failure of a coin stops the official run **before** any return is computed (fail closed); none is turned into a value, a skipped day or a zero. A missing day that the loader tolerates (up to 5 per coin) is not an error: it becomes an open that is absent from the grid, and then the strict rule of section 5.1 decides — the rule and comparator 1 are unpriced on any day on which they hold that coin, comparator 2 carries. That is why the diagnostic lists them (section 12).

### 13.2B Comparator-2 tests (frozen behaviour; `test_frozen_data_behaviour_reg2.py`, F23, stage A)

Only the **terminal** case is covered by a frozen test (`BuyAndHold.test_a_coin_whose_data_ends_is_marked_at_its_last_observed_open`, `test_trendsetup_v1.py` L444). The tests below cover what section 5.1 describes and what D8 asks the owner to accept. Each computes its expected value with an **independent** formula written in the test (its own forward-fill loop, not `_ffill`), compares `paper_track`'s `Rh` day by day to 1e-12, and passes on the frozen code as it is.

| ID | Case | Expectation |
|---|---|---|
| CMP-1 | A hold-set coin has an **internal gap** of three missing opens | the gap opens equal the last observed open; on the days whose both interval ends lie in the gap that coin adds no return |
| CMP-2 | **Resumed-open attribution** (same data) | the whole price change since the last observed open falls into the one day whose open `j+1` is the resumed open; the days inside the gap carry none of it; the sum over the gap days and that day equals the change of a coin observed every day |
| CMP-3 | **Terminal carry**: a coin whose data ends inside the window | carried to the end of the grid, no further return, no exit cost; also when the window ends before the grid end (extends the existing L444 test, which stops at the grid end) |
| CMP-4 | A hold-set coin has **no open at the first eligible day** | `base` is the carried earlier open; the first-day return uses it |
| CMP-5 | `Rh` is finite on every window day while the hold set is non-empty, **while rule and comparator 1 stay strict** on the same data: the rule and comparator 1 are `NaN` and flagged unpriced on every day on which they hold the coin with a missing open at `j` or `j+1` | comparator 2 never makes a day uncounted; the other two series do; `comparator2_missing_days` stays 0 |
| CMP-6 | The hold set is **empty** (`k = 0`: no coin was active at the decision before the first eligible day) | `Rh` is `NaN` on every window day; `comparator2_missing_days` (through the evaluator's `window()`) equals the number of window days |
| CMP-7 | **Cost**: internal gap, resumed open and terminal carry | the only cost on comparator 2 is the entry cost on the first day: `final = (1 − C_SIDE) × mean(last / base)` in every case; nothing is charged for a carry, a resumed open or the end of data; the coins of the fixture follow different price paths, so that a rebalanced computation gives a different value |
| CMP-8 | A hold-set coin has a bar **dropped by the close-time rule** whose open is retained | that open counts as an observed open (it is a finite entry of the grid), so it is not carried; a retained-open day and a carried day give different `Rh` |

### 13.3 What G does independently (not author tests)

G is asked, on the exact head under review, **not** to rely on the tests above for these points:

1. Build the substitution diff independently: `diff` of the frozen evaluator against F1 and of `TESTS` against F3, and read every changed line.
2. Compute the SHA-256 of every file named in sections 5.2 and 7 and compare with the prereg and the hash files.
3. Recompute the window ends and `L` by hand for the worked examples of 10.6 and for the real `merged_at` once it exists.
4. Read the workflow YAML of F7, F8, F9 and F25 line by line against 9.2 and 9.3, and check the frozen test strings of K2.
5. Read `verify_reg2_binding.py` and its tests; optionally write one more refusal case of its own.
6. Compare the REG2 prereg with the attempt-1 prereg and the hunk list C-A to C-M.
7. Read the PR-B comments D1 to D8 directly on GitHub (author, time, wording), read `merged_at` and the merge commit independently of C, and read the Actions settings state of D9 to D11 (the workflow states `disabled_manually`) — the owner performs and records D9 to D11, C does not.
8. Optionally re-run the author's mutation list; the counts of the author are not accepted without it.
9. **Differential run of the recording runner.** Write G's own fake loader, run the evaluator directly and through F21 on the same synthetic input (success, a loader failure, the M12 case), and compare output files, stdout and exit status byte for byte; read F21 line by line against the code boundary (7.3, F21).
10. **Replay check.** Replay a synthetic snapshot through F17 and break it on purpose (change a byte, delete a record, add a record, change a URL): each must give `NOT RECONCILED` and no listing.
11. **Data and comparator-2 behaviour.** Re-derive one internal-gap case of comparator 2 by hand and compare with `paper_track`; read DI-1 to DI-10 and CMP-1 to CMP-8 against the frozen code; confirm the REG2 wording of C-J and D8 equals what the code does (U15).
12. **Stage baselines.** At each stage, recompute the expected commit, tree, allowed paths and frozen hashes of section 14.1A without relying on C's table.

### 13.4 Workflow tests (in `test_reg2_registration.py`, stage A)

| ID | Target | Test | Mutation that must fail it |
|---|---|---|---|
| W-1 | F9 | The block step is the first entry of `steps:` of the only job, before every `uses:`, before the repository and ref checks | move it after the checkout |
| W-2 | F9 | The step and the job have no `if:`; the file has no `continue-on-error`; the script has no `\|\| true`, no `set +e` and ends in `exit 1` | add `if: false`; add `continue-on-error: true` |
| W-3 | F9 | The message contains the three required statements; the step text contains none of `Official evaluation`, `actions/checkout`, `--label`, `--d-min ` | add `actions/checkout` to the text |
| W-4 | F9 | Removing the inserted step reproduces the baseline file (`eff3d240…`) byte for byte | change another line |
| W-5 | F9 | The frozen `WorkflowConsistency` tests (`TESTS` L452–500) pass against the edited file | break an asserted string |
| W-6 | F9 | The step's `run` script, executed in `bash`, exits 1 and prints the reason | change `exit 1` to `exit 0` |
| W-7 | F7 | In order: repository, `GITHUB_WORKFLOW_REF` (full, equal to the REG2 workflow at `main`), `GITHUB_REF`, event; all before `actions/checkout`; the binding step before tests and evaluation; permissions exactly `contents: read` and `pull-requests: read`; one input `step` with the three options; `workflow_dispatch` only; no `--label`, no `--d-min ` | reorder two steps; add a permission |
| W-8 | F7 | No attempt-1 file name outside the allow-list (F-6 applied to the workflow) | reference `E0.txt` |
| W-9 | F7 | The hash steps check `CODE_SHA256_V1.txt` and `CODE_SHA256_EVAL_REG2.txt` and grep the prereg for every hash, for the workflow's own file hash and for the blocked old workflow's hash | drop one grep |
| W-10 | F10 | If U9 is approved: the same properties as W-1 to W-4 for the snapshot workflow, and its frozen tests still pass | as W-1 to W-4 |
| W-11 | F8 | The REG2 verify workflow has no `workflow_dispatch`, no market-data step, no network request by the test code and no network transfer other than the declared ones of the F8 Purpose row (checkout, the pinned actions and the Python runtime they set up, and `pip install numpy==2.5.3`), permissions exactly `contents: read`, no `github.token` or `secrets.` text (the runner check of W-16 is not here, it is F25), and path filters that include every REG2 path **and** `.github/workflows/run-trend-eval.yml` | remove a path; add a request to `api.github.com`; add `actions: read` |
| W-12 | F7 | The step named `Official evaluation` starts `run_official_reg2.py` with the argument list of the frozen step with the REG2 names substituted (the positional `step2` or `step3`, `--window` for `step2`, `--e0-file specs/trend-setup/E0_REG2.txt`, `--d-min-file specs/trend-setup/D_MIN_REG2.txt`, `--out`) and **no other parameter**; no step starts `evaluate_trend_steps_reg2.py` directly; two `actions/upload-artifact` steps with `if: always()`, named `trend-eval-reg2-official-<step>-a<run_attempt>` and `trend-eval-reg2-snapshot-<step>-a<run_attempt>`, both `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` with neither `archive` nor `overwrite` set, followed by the step `Record artifact identity` with `if: always()` that prints the record block with the values passed through `env:`; no other step of F7 prints the block marker lines; whose paths are exactly the evaluator's output directory and the snapshot directory; both retain 90 days | start the evaluator directly; drop `if: always()`; add a parameter |
| W-13 | F20 (test in `test_diagnose_uncounted_days_reg2.py`, F18, PR-D) | `workflow_dispatch` only; exactly two numeric inputs, the run id and the run attempt of an official run (the manifest hash is never typed); permissions exactly `contents: read` and `actions: read`; no `push`, `schedule` or secret; the first step is the guard of the F20 row, with no `uses:` and no token before it, and it prints the two SHAs; `actions/checkout` has `persist-credentials: false`; every `uses:` is one of the three actions at the commits of section 9.3; the texts `github.token` and `secrets.` appear only in the `env:` of the F24 step; the provenance check (workflow file `run-trend-eval-reg2.yml`, branch `main`, event `workflow_dispatch`, conclusion `success`) comes before the download and before F17; the record-block rules, the artifact-digest check, the size limits and the member rules come before F17; the report directory differs from the official and snapshot directories; the label `DIAGNOSTIC ONLY` is present | drop the provenance check; add `actions: write`; move `actions/checkout` before the guard; compare another ref; give the token to the F17 step; remove `persist-credentials: false`; use a tag for one action; add a fourth action; stop printing `GITHUB_WORKFLOW_SHA` |
| W-14 | F7 | No job and no step has `if:` except the two artifact uploads, the step `Record artifact identity` and the step summary, which have exactly `if: always()`; there is no `continue-on-error`, `\|\| true`, `set +e` or `hashFiles`; no step script discards an exit status | add `continue-on-error: true` to the binding step; add `if: false` to the job; add `\|\| true` to a hash step |
| W-15 | F8, F25 | No job and no step has `if:` at all; there is no `continue-on-error`, `\|\| true`, `set +e` or `hashFiles`; no step script discards an exit status | the same three mutations on F8 and on F25 |
| W-16 | The action pins in F7, F8 and F25 (test in F4) and the job `archive-fixture` of F25 | Test: every `uses:` in F7, F8 and F25 is exactly `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1`, `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` or `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9`; every checkout has `persist-credentials: false`; no upload sets `archive` or `overwrite`; F25 has `permissions: {}` at workflow level and exactly `actions: read` on its job. Job: uploads two synthetic folders with the file names of the official and snapshot artifacts, under names ending in `-a<run_attempt>`; downloads each zip by id (token only to `api.github.com`, the `Location` fetched without it and not printed); requires that the members are exactly the expected names and that every entry satisfies the member rules of F24 rule 6, that SHA-256 of the zip = the `artifact-digest` output = the API `digest` without `sha256:`, and that `size_in_bytes` = the zip size. When `run_attempt` > 1 it also requires that the artifacts of attempt 1 are still listed under their own names with other ids. The job also has, in this order, a step that prints `REG2-SENTINEL-BEFORE`, a step named `Record artifact identity` that prints a synthetic record block, and a step that prints `REG2-SENTINEL-AFTER`. As attempt 2 it requests, for the job of attempt 1, the log of the step `Record artifact identity` by the `number` that the job list gives, and requires that this log holds the six lines of the block and neither sentinel. It records the line format of that log, the redirect status, and the host names of the redirects for that log and for each of the two artifact downloads, and requires that every one of these hosts passes both tests of F24 rule 2, with the list it reads from `$GITHUB_API_URL/meta` in the same job, and records which of the two lists held each host. It also requires that `GITHUB_REPOSITORY_ID` of the runner equals `repository.id` and `head_repository.id` as the run endpoint of this attempt answers them. If this check fails, the step-log channel does not work as F24 rule 1(d) says: nothing falls back to another source, PR-A is not approved and the question returns to G and O. It is settled before PR-B, because F7 cannot change after registration. O re-runs the job once on the PR-A head before G approves it; G runs nothing and reviews the log and the artifacts of attempt 2 itself | move the upload pin of F7 and F25 to another commit; add `overwrite: true`; change one expected name; compare with a changed digest; print a sentinel inside the record step; ask for the step by its position instead of its `number`; expect another repository id; narrow the host pattern; remove a used name from the published list; use a tag for one action; add `contents: read` to the job of F25 |

The forward-substituted `WorkflowConsistency` tests inside F3 additionally act on the REG2 workflow (they assert `workflow_dispatch`, the REG2 input and hash-file strings, the repository and workflow-reference checks before the checkout, and the branch check before `Official evaluation`).

### 13.4A Recording-runner tests (`test_run_official_reg2.py`, F22, stage A)

All use a fake loader and a fake `default_http_get`; nothing touches the network. "Evaluator-direct" means `evaluate_trend_steps_reg2.main` called with the same arguments and the same fake loader.

| ID | Case | Expected | Mutation that must fail it |
|---|---|---|---|
| RUN-1 | Evaluator-direct against evaluator-via-runner on identical synthetic input, for `step2 --window 12`, `step2 --window 24` and `step3`, with an injected clock | the output files `eval_<step>.md` and `eval_<step>.json`, the **stdout** and the exit status are byte-identical; stderr differs only by the one final line `SNAPSHOT_MANIFEST_SHA256=<hex>` | print one extra line to stdout; change one argument |
| RUN-2 | The same comparison under every loader failure: a coin excluded by a `DataError`; host failures with retries (`URLError`, `OSError`, `ValueError` from the fake `http_get`); fewer than 8 coins; the uncaught `ValueError` of M12 (DI-9) | same exit status, same exception type and message, same stdout and stderr (apart from the one runner line), and no output file in either run | swallow an exception; change an exit status |
| RUN-3 | Recorder transparency (unit): ok text; each exception family (`URLError`, an `OSError` subclass, `TimeoutError`, `ValueError`, an exception outside the loader's `except` tuple) | returns the identical text or re-raises the identical exception (same type, arguments and message); one record per call in call order with URL, host, outcome, byte count and SHA-256; the real function receives the same arguments | return `text.strip()`; swallow an exception; call the real function twice |
| RUN-4 | Wrapper spy: arguments and result; restore | the wrapper passes the loader's `end_ms` unchanged and adds only `http_get=<recorder>`; it returns the **identical** `(datas, notes)` objects; the module attribute is restored after `main` returns and after it raises | pass another `end_ms`; skip the restore |
| RUN-5 | Arguments and environment | `sys.argv` handed to `main` equals the runner's own `sys.argv`; the environment variables are identical before and after; the official-context check sees the same values | append an argument; set an environment variable |
| RUN-6 | AST scan of F21 | imports only the frozen modules and an allow-list of standard-library modules (`hashlib`, `json`, `os`, `pathlib`, `sys`, `time`, `datetime`, `stat`, `importlib.abc`, `importlib.util`); no reference to `evaluate_step2`, `evaluate_step3`, `paper_track`, `window`, `grid`; no `socket`, `urllib`, `http`, `requests`, `subprocess`; and in F21's own source no use of the built-ins `eval`, `exec`, `compile` or `__import__`, as a name or as an attribute of `builtins`. This does not forbid running a module: F21 runs module code only through the `exec_module` call of its own loader in the loop of rule (1), and that standard-library method itself calls `exec` on the code compiled from the hashed bytes. On Python 3.12, on temporary copies of the directory, each of these stops F21 before any code of the directory runs (a marker file proves it): a start without `-I`; a missing `.py` with a malicious `.pyc` of the same name; an added `.pyc`, `.so`, sub-directory or symbolic link; an added `.py` named like a standard-library module; one changed byte in one of the three files; one of the three names already in `sys.modules`. A planted unchecked-hash file in `__pycache__` is never executed, and a further module loaded from the directory stops F21 before `main`. A file replaced on disk after F21 has hashed it and before F21 loads it never runs: a harness outside the directory wraps `hashlib.sha256` and replaces the file, the test checks that the replacement happened (the frozen pin check of V1 may then stop the run), and a loader that reads the path again must fail this test | add one forbidden name |
| RUN-7 | Write boundary | every file F21 creates lies inside `eval_reg2_snapshot_out/`; the evaluator's two output files have the same bytes before and after the sealing step; F21 succeeds when the evaluator's output directory is read-only after `main` | write into the output directory |
| RUN-8 | Replay round trip | the recorded `raw_responses.jsonl` replayed through the frozen `load_universe_v1` with the replay `http_get` of F17 gives loader notes and per-coin `data_hash_v1` equal to those of the recorded run, also for a run with host failures and retries | drop a record; record a different text |
| RUN-9 | The wrapper is really in the path | with the wrapper bypassed the snapshot has no calls and F21 exits 3 although a verdict was produced; with it active the number of records equals the number of loader requests | bypass the wrapper |
| RUN-10 | Recording failure | an unwritable snapshot directory or a write error inside the recorder: the loader still receives its response, the evaluator finishes, the verdict files equal those of an uninstrumented run, no exception reaches the loader, and F21 exits 3 | let the recorder's exception propagate |

The RUN tests are the controls behind arguments 2 to 7 of 12.3.2. They are written by the author of F21 (R-AUTHOR); G runs its own differential check (13.3 item 9).

### 13.5 Binding and calendar tests (`test_verify_reg2_binding.py`, stage A with fakes)

**Binding (B).** The check numbers refer to the table in section 10.4.

| ID | Case | Expected |
|---|---|---|
| B-1 | event is not `workflow_dispatch` | refuse |
| B-2 | environment repository, ref or workflow reference is wrong | refuse |
| B-3 | `REG2_BINDING.txt` missing | refuse |
| B-4 | binding file malformed (missing key, extra key, bad hex, bad timestamp) | refuse |
| B-5 | `PR_NUMBER` differs from `REG2_REGISTRATION_PR` in the prereg (**wrong PR number**) | refuse |
| B-6 | API: PR not merged (**unmerged PR**) | refuse |
| B-7 | API: `base.repo.full_name` differs (**wrong repository**) | refuse |
| B-8 | API: `base.ref` is not `main` (**wrong base**) | refuse |
| B-9 | API: `merge_commit_sha` differs (**wrong merge commit**) | refuse |
| B-10 | API: `merged_at` differs by one second (**wrong merged timestamp**) | refuse |
| B-11 | API: `head.sha` differs from `APPROVED_HEAD_SHA` | refuse |
| B-12 | merge commit absent from the repository, or not an ancestor of the running commit | refuse |
| B-13 | merge commit has one parent (squash or rebase), or its second parent is not the approved head | refuse |
| B-14 | prereg hash at the merge commit differs from `PREREG_SHA256` (**wrong prereg hash**) | refuse |
| B-15 | prereg in the working tree differs from the one at the merge commit (**modified prereg content**) | refuse |
| B-16 | `E0_REG2.txt` missing (**missing E0 file**) | refuse |
| B-17 | `E0=` differs from `MERGED_AT` by one second (**wrong E0**) | refuse |
| B-18 | one of the three ends differs by one day (**wrong end date**) | refuse |
| B-19 | `E0=` equals the attempt-1 value `2026-12-04T11:03:16Z`, or is earlier | refuse |
| B-20 | a registered-set file differs from its state at the merge commit | refuse |
| B-21 | `E0_REG2.txt` or `REG2_BINDING.txt` exists in the tree of the merge commit | refuse |
| B-22 | positive control: all fields consistent → exit 0 and the output lists PR number and URL, merge commit, `merged_at`, approved head and the hashes | pass, output complete |
| B-23 | API failure modes: HTTP error, timeout, malformed JSON, missing field, wrong type, rate-limit answer | refuse (fail closed) |
| B-24 | the script opens no file for writing except the step summary | pass |
| B-25 | the real default transport, with the lowest-level opener patched, issues only `GET` to `api.github.com` | pass |

The reviewer's twelve cases map as stated in section 10.4 (B-5, B-6, B-7, B-8, B-9, B-10, B-14, B-15, B-17, B-18, B-3, B-16). Each check of 10.4 is mutated once (the check removed) and the matching B-test must fail.

**E0 and calendar (E).**

| ID | Case | Expected |
|---|---|---|
| E-1 | Timestamp parser accepts only `YYYY-MM-DDTHH:MM:SSZ`; rejects offsets, fractions, lower-case `z`, dates only | as stated |
| E-2 | Ends and `L` of the eight worked examples of 10.6 equal the table, in the binding script's own implementation, in the frozen `expected_ends`, and in a third calendar-based reference | all equal |
| E-3 | Sweep over a date range fixed in PR-A and over 12, 24 and 36 months: the binding implementation equals the frozen `expected_ends` | no disagreement |
| E-4 | `L = (END date − E0 date) − 1` equals the number of counted calendar days on a synthetic daily grid, for every example date | equal |
| E-5 | `merged_at` at `…T23:59:59Z` and one second later give different E0 dates and different ends | as computed |
| E-6 | 29 February as E0 date gives 1 March in all three target years; 28 February and 1 March give no fallback; a leap day inside a window is an ordinary day; **`d0 = 2019-02-28`: 29 Feb 2020 is not in the 12M window and is in the 24M and 36M windows; `d0 = 2019-03-01`: it is in all three**; `2020-02-28` and `2020-02-29` give the same `L` | as stated (10.6) |
| E-7 | The clock guard: `now < END + 1 day` refused, `now = END + 1 day` allowed, with an injected clock (the frozen test `Cli.test_an_incomplete_window_is_refused_without_network`, `TESTS` L749, covers the same refusal) | as stated |
| E-8 | No non-test REG2 file (F1, F2, F5, F7, F8, F9, F13, F14, F17, F19, F20, F21, F24, F25) contains `E0=`, `STEP2_END=`, `STEP2_END_12M=`, `STEP2_END_24M=` or `STEP3_END=` followed by four digits and a hyphen, except the quoted attempt-1 values; the test files F3, F4, F6, F18, F22 and F23 are excluded by name because they build synthetic fixtures with such values (the frozen tests do); F15, F16 and record files are not scanned; a file of a later stage is scanned once it exists, at PR-D too | none |

### 13.6 Diagnostic tests (`test_diagnose_uncounted_days_reg2.py`, PR-D)

All use **recorded synthetic snapshots** built in the test (a synthetic universe served by a fake loader through the recorder of F21) and the replay of F17. None touches the network.

| ID | Case | Expected |
|---|---|---|
| D-1 | The banner is the first line of the report and present in the JSON | present |
| D-2 | Refuses while `now < END + 1 day` (injected clock) | refuse |
| D-3 | Sentinel and allow-list: the paper track is replaced by values with a recognisable pattern; the JSON contains only allow-listed keys; no price, return, equity, drawdown, ratio, bootstrap or verdict-like field | none printed |
| D-4 | Constructed data with fewer than three active coins; a held coin with a missing open at `j`; the same at `j+1`; a comparator-1-only case | `THIN`, `UNPRICED_RULE`, `UNPRICED_COMP1` assigned to the right coins and days |
| D-5 | A gap between two observed bars | `OPEN_ABSENT_GAP`, with the dates and the covering snapshot pages |
| D-6 | A coin ending early | `OPEN_ABSENT_AFTER_LAST_BAR`, with the page where the coin's data ends |
| D-7 | An early-close bar | `EARLY_CLOSE_DROPPED` informational; no count changes |
| D-8 | An internal gap of a hold-set coin with a resumed open | `COMP2_CARRY_INTERNAL` and `COMP2_RESUMED_OPEN` with the exact dates and the carried-days count; the day stays counted; no price printed |
| D-9 | A terminal carry and a carried base | `COMP2_CARRY_TERMINAL` and `COMP2_BASE_CARRIED` with the exact dates |
| D-10 | An empty hold set (`k = 0`) | `COMP2_NOT_FINITE` on every window day and counted in the reconciliation; with `k > 0` it never appears |
| D-11 | Reconciliation identities of 12.5 (4 to 7) on every constructed case, including zero uncounted days; the official JSON counts equal the diagnostic's; a changed official count | hold; `NOT RECONCILED`, non-zero exit, no listing, verdict untouched |
| D-12 | No network: F17's own source imports no `urllib`, `http` or `requests`; outside an isolated namespace F17 stops before any frozen import (negative control) and inside `unshare --net` the five checks pass (positive control; Gate 7 requires its output from the CI run of the exact PR-D head, and a runner that cannot isolate fails the test, it is not skipped); a replay without `http_get` is stopped by the guard; the guard's exception is neither `OSError` nor `ValueError`; any hit gives `NOT RECONCILED` | pass |
| D-13 | One byte of `raw_responses.jsonl` changed | refuse: integrity check fails, no listing |
| D-14 | `SHA256SUMS` or `manifest.json` missing, malformed or altered; `--expect-manifest-sha256` given and different; not given | refuse; refuse; refuse (`NOT RECONCILED`, the argument is required) |
| D-15 | The replay asks for a request that is not the next recorded one (missing, extra, different URL, different order) | refuse, `NOT RECONCILED` |
| D-16 | A recorded response that the replay never consumes | refuse, `NOT RECONCILED` |
| D-17 | A cell of the replayed notes differs from the `## Data` table; the header differs; a row has other than seven cells; a symbol is missing, duplicated or extra; an official report holds an `EXCLUDED` row | `NOT RECONCILED`, no listing |
| D-18 | Recorded failures: host errors, retries, host fallback, a coin excluded | replayed to the same notes text, the same exception names in the reasons, the same stop as the evaluator |
| D-19 | The hashes of the official output files differ from those in the manifest | refuse |
| D-20 | Write boundary and registered set: F17 writes only into its own directory (the official and snapshot directories are read-only and unchanged by hash), is not in the registered set (F-17) and calls neither `evaluate_step2` nor `evaluate_step3` (AST check) | pass |
| D-21 | F24, requests, token and redirects: the real transport with only its lowest-level opener replaced by a fake that records every request and answers as `api.github.com` and as a storage host | every request with the token goes to `api.github.com` and is on the list of rule 1; the storage host receives no `Authorization`; stop (separate cases): a redirect of a metadata request, a second redirect, a `Location` that is not `https`, carries user information or another port, or names a host that does not match the pattern as a whole (among the cases: the right name with a suffix, and with a prefix), or one that matches but is not anywhere in the answer of (g), or one that is in the two lists of rule 2 but does not match, or one that matches and is listed only elsewhere in the answer (for example under `domains.website`); also stop when the answer of (g) is missing, malformed or holds only wildcard entries; no part of the `Location` but its host name is in any output or file, also when the storage host answers 403. A default `urllib` opener, printing the URL of the error, following a second redirect, accepting any host, an unanchored pattern, a pattern match without the published list and a search of every list under `domains` must each fail this test. It does not replace W-16 on a runner |
| D-22 | F24, step log: the job and the step come from the job list of this run and attempt; the only log requested is that of rule 1(d), with that job `id` and that step's `number`; in it one BEGIN and one END line with this run and attempt; six keys once each | the fake gives the step a `number` that differs from its position and serves a different, wrong block for every other step number and for the job log, so only the right request passes. Stop on: a job of another run or attempt, even with a correct block; a job with another `head_sha`; two jobs; the step missing, skipped, failed or present twice; 404 or 403 from the step log, after which the job log is not requested; a second block; another attempt in a marker; a key missing, repeated, malformed or extra. A key line outside the block is ignored; a step log with the echoed script and `env:` block is accepted. A fall-back to the job log and the use of the step's position must each fail this test |
| D-23 | F24, run and artifact identity: every field of rules 3 and 5, and run, attempt and the two SHAs of the manifest | each value changed one at a time: stop, among them an artifact `id` other than the logged one, `size_in_bytes` one byte off, a digest without the prefix or in upper case from the API, a logged digest with a prefix, another `<step>`, two different steps in the two names; with a wrong value of rule 3 from the attempt endpoint, `conclusion` `failure` included, no log and no artifact is requested |
| D-24 | F24, members and limits, with scaled-down limits, one assertion of the registered values and one of the three member lists | each limit passes at the limit and stops one byte over; incompressible files at every file limit pass the archive limit; a directory that understates a size still stops; stop on: a missing or extra member, a directory entry, `../x`, an absolute name, a backslash, a second entry of one name, a symbolic link, device or FIFO type, the encryption flag, another flag bit, another compression method. A zip with deflated regular files and data descriptors passes |
| D-25 | F24, trust root (static, and with the fake transport) | the constant is one literal of 40 hex digits that no code path replaces, and it equals `MERGE_COMMIT_SHA` of the `REG2_BINDING.txt` of the checkout; stop on: a binding at `head_sha` that names another commit; any path of the registered set, or F7 at `GITHUB_WORKFLOW_SHA`, with another blob than at the constant. Taking the root from the binding file must fail this test |

### 13.7 Existing frozen tests that already cover the invariants (reused unchanged)

| Invariant | Frozen test (file, line) |
|---|---|
| Calendar days equal the paper track's; wrong end refused | `TESTS` `WindowAndMdd.test_calendar_days_equal_paper_track_and_a_different_end_is_refused` (L105) |
| Window incomplete until the grid reaches the exclusive end | `TESTS` L121 |
| A day counts only if rule, comparator 1 and comparator 2 all have a return | `TESTS` L151 |
| A day without a return and without a reason is refused | `TESTS` L162 |
| A finite return with a thin or unpriced flag is refused (the evaluator-side P2-03 finding, Appendix A) | `TESTS` L171 |
| The real paper track always explains an uncounted day | `TESTS` L183 |
| 100% coverage; a coverage failure never extends | `TESTS` `Step2.test_every_calendar_day_must_be_counted_and_a_coverage_failure_never_extends` (L271); `Step3.test_one_uncounted_day_is_inconclusive_before_any_other_verdict` (L409) |
| Leap day becomes 1 March; wrong ends refused | `TESTS` L82, L90 |
| Missing open of a held coin is unpriced, never zero; stale coin is cash with unchanged denominator | `test_trendsetup_v1.py` L193 |
| Thin day (fewer than three active coins) is not counted and not skipped from the books; exactly three is enough | `test_trendsetup_v1.py` L228, L237 |
| Delisted coin stays cash; exit cost once | `test_trendsetup_v1.py` L266 |
| Comparator 2, **terminal case only**: a coin whose data ends is marked at its last observed open | `BuyAndHold.test_a_coin_whose_data_ends_is_marked_at_its_last_observed_open`, `test_trendsetup_v1.py` L444. **Internal gaps, resumed opens, carried base and the empty hold set are covered by no frozen test**: new CMP-1 to CMP-8 (13.2B) |
| Early-closed bar is dropped from the indicators; its open is a valid price; an unusable open stays unpriced | `test_trendsetup_v1.py` L548, L585, L607 |
| Malformed close time is a data error | `CloseTime.test_malformed_close_time_is_a_data_error`, `test_trendsetup_v1.py` L537–546 (= DI-7) |
| An early-close bar with an unusable open stays unpriced (`nan`, `0`, negative, off-boundary, kept time) | `test_a_dropped_bar_with_an_unusable_open_stays_unpriced`, `test_trendsetup_v1.py` L607–614 (= DI-8, partly; `inf` and non-numeric values added) |
| An inconsistent OHLC bar is rejected | `test_malformed_rows_rejected`, `test_trendsetup.py` L266 (inconsistent OHLC only) |
| A failing host excludes a coin; too few coins is an infrastructure failure (V0 loader) | `test_universe_excludes_failures_and_requires_enough_coins`, `test_trendsetup.py` L273 |
| The fixed universe must be complete; `main` stops before any return is computed | `FullUniverse.test_a_complete_universe_passes_and_any_missing_coin_stops_the_evaluation` (`TESTS` L711) and `test_main_stops_before_any_return_is_computed_when_a_coin_was_excluded` (`TESTS` L725) |
| **Not covered by any frozen test:** duplicate candle, unordered candles, off-boundary kept bar, non-numeric / zero / negative / NaN / infinite price of a kept bar, more than 5 missing days, the uncaught `ValueError` of M12 | new DI-1 to DI-6, DI-9, DI-10 (13.2A); DI-3(b) in part by L607–614 |
| First counted day follows the decision strictly after E0 | `test_trendsetup_v1.py` L374 |
| Official context only in the official workflow on `main`; a fork is never official | `TESTS` L657, L668, L682 |
| Report status cannot be forged | `TESTS` `RenderStatusCannotBeForged` (L528–580) |
| Frozen files verified; changed file or missing hash line refused | `TESTS` L603, L608, L622 |

These are the author's tests of the author's code (limits: section 15, R-AUTHOR).

### 13.8 Checks that are not tests

`scripts/check_all.sh` on each head; `git diff --stat` against the base shows exactly the files the pull request is allowed to touch; the 13 frozen hashes unchanged; no workflow dispatched; the PR head SHA printed and quoted in every report. CI success is **not** review and is not reported as review.

---

## 14. Implementation order and gates

Roles: **C** = implementation lead (Claude); **G** = independent reviewer (GPT, relayed by the owner); **O** = the owner (final approver, the only person who merges, dispatches and posts decisions). Nothing in this section is authorised until section 18 is satisfied.

### 14.1 Gates 0 to 8

| Gate | Purpose | C does | G does | O does | Pass criteria and evidence | Stop if |
|---|---|---|---|---|---|---|
| **0 — Baseline** (before any work, and again before **each** later gate) | Prove the starting state **of the current stage** (14.1A) | Read-only: live `main` SHA and tree; `git log --first-parent` and `git diff --name-status` since the previous stage; the 13 frozen hashes and the registered-set hashes as the stage table states them; workflow list and **states** (D9–D11); ruleset; branches; open pull requests; prints the output | Reads the output and recomputes the stage entries independently (13.3 item 12) | — | `main` equals the **expected commit and tree of the current stage** — ST-0 `90062d29…` (or a declared ST-0′) before PR-A; after each merged PR the exact merge commit named in that PR's approval (14.1A); the first-parent history `90062d29..origin/main` is exactly the approved merge commits recorded in the stage records (14.1A rule 4), in order, each with the approved head SHA as its second parent, apart from commits that G has declared in writing as a baseline (ST-0′, ST-4′); any other commit stops before the next step (S-1 in a protected path, S-1b otherwise); the changes since the previous stage equal the approved file list; frozen and registered-set hashes equal the stage table; no open pull request touches a protected path except an approved one | An **undeclared** change in a protected path (S-1); any other unplanned change on `main` (S-1b); a frozen or registered-set hash differs from the stage table |
| **1 — Plan approval** | Freeze the plan | Prints the SHA-256 of this file; changes nothing afterwards | Reviews the exact bytes, including 12, 13.2A, 13.2B, 13.4A and 14.1A; findings or approval name the SHA-256 | Approves the plan, answers U1–U15 that need him, accepts or rejects risk R-WRITE in writing after making the private list that its row asks for (the list is not committed), gives the explicit go for PR-A (`GO-PR-A`), and **performs D9–D11 himself** (disable the three old workflows in the Actions settings): recommended immediately after the approval and no later than Gate 3 | Both approvals name the same SHA-256; no open blocking finding; the items that block a later gate (D8 and U15 block Gate 4; U13 blocks Gate 2; U14 blocks the closure of Gate 8) are either answered or consciously deferred in writing to that gate; O's written answer on R-WRITE is quoted; C's read of the three workflow states is quoted (a state other than `disabled_manually` is reported as such and the protection is **not** called complete) | Any byte changes after approval (approval void); any blocking finding open |
| **2 — PR-A build** | Implement REG2 code, tests, workflows, the recording runner and the old-workflow block | Branch `reg2/pr-a-code` from `main` at ST-0 (or a declared ST-0′); commits in the order of 14.2; Draft PR; runs `scripts/check_all.sh`; runs and records the author mutation list (13.1); prints the head SHA; **stops committing** | — | — | The diff touches only F1–F12, F21–F23 and F25; the 11 permanently frozen files are unchanged; `run-trend-eval.yml` is changed only by the one inserted step (and `run-trend-setup-v1.yml` only if U9 is approved); F-1 to F-7, F-12 to F-17, W-1 to W-12 and W-14 to W-16, B-1 to B-25, E-1 to E-8, RUN-1 to RUN-10, DI-1 to DI-10 and CMP-1 to CMP-8 pass (F-4 under the stage-A rule); CI green (not review); no workflow dispatched | Any frozen file changed outside F9/F10; a test skipped outside the stage rule; U13 not answered |
| **3 — PR-A review and merge** | Independent review of the exact head, then merge | Fixes findings (every fix is a new head; the approval is per SHA); verifies the head is unchanged before merge; after the merge records **stage ST-1** (14.1A) | Reviews the exact PR-A head by 13.3 (including the differential run of the runner, item 9); reports on F21 separately (line-by-line review, RUN-1 to RUN-10 results); approves a named SHA; recomputes ST-1 independently | Approves naming the SHA; merges PR-A with a **merge commit** (no auto-merge) | G approval for the SHA; O approval for the same SHA; head unchanged at merge; after the merge `main` equals ST-1: exactly the approved file list, the second parent is the approved head | A blocking finding; head differs from the approved SHA; squash or rebase used; ST-1 differs from the approved file list |
| **4 — PR-B draft and owner decisions** | Write the registration text and record the decisions | After Gate 3: branch `reg2/pr-b-registration` from the ST-1 `main`; opens a **Draft** PR; writes the REG2 prereg (the attempt-1 text with C-A to C-M only), `D_MIN_REG2.txt` and inventory rows; commits the PR number line `REG2_REGISTRATION_PR=<n>`; after the owner has posted the decisions, copies their URLs and UTC times into the prereg; **stops commits** and reports the head SHA | Approves the wording of D6 to D8 before they are posted and confirms that the D8 wording equals the code (U15) | **Posts D1 to D8 himself**, each as a separate comment, in the exact words of 6.3 | Eight comments present, wording equal to 6.3, posted by O; F-8 to F-12 pass; only F13, F14 and inventory rows changed | A decision missing, reworded, or not posted by O; D8 declined or changed (S-20); any registered-set file other than F13 and F14 changed |
| **5 — PR-B review, approval and the registration event** | Register REG2 | Verifies the head is unchanged; after the merge reads `merged_at` and the merge commit SHA from the API, prints them and records **stage ST-2** | Reviews the exact head (13.3, including the comment URLs); approves a named SHA; reads `merged_at` independently after the merge | Approves naming the SHA; marks the Draft ready; merges with a **merge commit**, no auto-merge, away from the UTC date change (10.8) | Approval names the SHA; head unchanged; `merged_at` read by C and by G agree to the second; the merge commit that the API names, read also with `git`, has two parents and the second is the approved head; ST-2 equals the approved file list | Squash or rebase; head changed; `merged_at` reads differ |
| **6 — PR-C (E0 record)** | Record E0 and the binding data | Branch `reg2/pr-c-e0` from the ST-2 `main`; writes F15 and F16 from the API values; computes the ends with the frozen rule; runs the binding check read-only against the real API (no market data); after the merge records **stage ST-3** | Recomputes the ends by hand; reads the API independently; reviews the exact head; approves a named SHA | Approves naming the SHA; merges with a merge commit | `E0_REG2.txt` equals `merged_at`; ends equal G's hand calculation; B-tests and F-18 pass; no registered-set file changed; ST-3 equals the approved file list | Value differs; E0 equals or precedes the attempt-1 E0; a registered file changed |
| **7 — PR-D (diagnostic) and readiness** | Have the per-day listing tool reviewed before it is needed | Writes F17–F20 and F24 (synthetic tests only, F24 against a fake transport, replay of recorded snapshots, no network); updates STATUS and ROADMAP with the **real** dates now known; prints the head SHA; after the merge records **stage ST-4** | Reviews the exact head, including the replay checks (13.3 item 10); reads `merge_commit_sha` of PR-B from the API and names it (F24 rule 8); approves a named SHA | Approves naming that SHA and that merge commit; merges with a merge commit | D-1 to D-25 and W-13 pass; the diagnostic is outside the registered set (F-17); STATUS says "REG2 registered at E0 …; no evaluation before …" with the real dates; ST-4 equals the approved file list | Diagnostic imports a verdict function to change a result, makes a network attempt or its own source imports a network module other than `socket` for the guard, or can fall back to a download (these refer to F17; for F24 the gate stops if it breaks rule 1, 2 or 8 of its rules: the token anywhere but `api.github.com`, a request outside the list, any other redirect, a printed signed URL or a trust root from anywhere but the constant); any real-data run before the window closes |
| **8 — Official evaluation** | Run the preregistered evaluation | Gate 0 at the ST-4 baseline (or a descendant that G has shown differs from ST-4 only outside the protected paths, declared as ST-4′); prints the registered-set check and the earliest-evaluation instant; reads the log; copies **both artifacts** (official outputs and the snapshot) with their SHA-256 into a documentation record **before the 90-day retention ends** (U14); runs nothing | Reads the log, the binding output and the report; checks `official run: True`, no label, the manifest hash in the log and that the Git blob of F7 at `GITHUB_WORKFLOW_SHA` and at the run's `head_sha` each equals the approved blob; after the run checks that the diagnostic reconciles, or that the record states why it was not run | At or after the earliest evaluation instant of the chosen step, dispatches `run-trend-eval-reg2.yml` from `main` (**the only official dispatch for this step and evaluation instant**; `step2-12`, `step2-24` and `step3` each have their own, Gate 8 is repeated for each with a new ST-4′ record, `step2-24` only under the extension condition of the pass criteria, and the same step is repeated only under U1 or U5, each attempt recorded separately); afterwards, only if the `Official evaluation` step ended with exit status 0 and the attempt concluded `success`, dispatches the diagnostic F20 once for that run id and attempt (it is not official and prints no result); in every other case F20 is not dispatched | Binding output complete; before a `step2-24` dispatch the extension condition of the preregistration is met: the official 12-month `eval_step2.json` for the same `E0` has `step: 2`, `official: true`, `final: false`, `window_complete: true`, `uncounted_days: 0`, `counted_days` equal to `calendar_days`, `status: "INCONCLUSIVE"`, `reason: "d_min"`, `extend: true` and `d_min` equal to the registered value, and in the line `- window: E0 = …, end (exclusive) = …` of its `eval_step2.md` the first timestamp is that `E0` and the second is the 12-month end computed from it by the preregistered rule, `expected_ends(E0)["STEP2_END_12M"]` (in every other case, and while no 12-month result exists, `step2-24` is never dispatched); evaluation completes; the snapshot artifact exists with a printed manifest hash; report carries the preregistered verdict word only; the diagnostic, where F20 ran, reports `RECONCILED` or `NOT RECONCILED` exactly as it is; otherwise the record states which other case of AC-R6 applies | A refusal is never worked around; a loader or binding failure is reported as it is (U5 for retry); exit 3 of the runner (snapshot incomplete) is reported and D3 is not claimed; the diagnostic never falls back to a download; the old workflow is never used |

### 14.1A Stage baselines — what "unchanged" means at each stage

Revision 1 compared every gate with one baseline (`90062d29…`) and, at the same time, required PR-A to change `main`: Gate 0 and stop condition S-1 therefore contradicted the plan itself. Revision 2 introduced one expected state **per stage**. The baseline of every later stage is the exact merge commit and tree of the pull request that created it, named in that pull request's approval and read from the API by C and by G. **This plan does not state those SHAs in advance and never invents one.**

**Protected paths (P).** Everything under `research/trend-setup/`, `specs/trend-setup/` and `.github/workflows/`, plus the files of 5.2 wherever they are, plus every registered-set file once it exists. A change in P is *declared* only if it appears in the approved file list of a pull request that has been merged.

| Stage | When it holds | Expected `main` commit and tree | Changes allowed since the previous stage | The 11 permanently frozen files | The 2 declared-edit workflows | Registered-set files |
|---|---|---|---|---|---|---|
| **ST-0** | Gates 0–2, before PR-A is merged | commit `90062d2987157804feaec81d871ff2839e2eb0f9`, tree `fa0767498bb9470e2c3db274545f893956570216` (3.1; live read on 2026-12-12) | none (the plan file F12 is untracked and not on `main`) | hashes of Appendix E.1 | `run-trend-eval.yml` `eff3d240…`, `run-trend-setup-v1.yml` `c05f48f4…` (E.1) | none exist |
| **ST-0′** (optional) | before PR-A is merged, if `main` has moved | a descendant of ST-0 declared in writing by G, commit by commit | only paths outside P | hashes of Appendix E.1 | as ST-0 | none exist |
| **ST-1** | after PR-A is merged (Gates 3–4) | the **PR-A merge commit** named in O's merge approval, and its tree | exactly the PR-A file list: F1–F9, F11, F12, F21–F23, F25 (F9 is an edit), and the edit F10 only if U9 is approved; nothing else | unchanged (E.1) | `run-trend-eval.yml` = the hash of the approved PR-A version (G computes it; removing the one inserted step reproduces `eff3d240…`, W-4); `run-trend-setup-v1.yml` = `c05f48f4…` unless U9 is approved, then the approved hash | F1–F7, F9, F21–F23 and the unchanged V0, V1 and `CODE_SHA256_V1.txt` equal their state at the PR-A merge commit **from now on** |
| **ST-2** | after PR-B is merged (the registration event; Gates 5–6) | the **PR-B merge commit**, and its tree | exactly the PR-B file list: F13, F14 and record rows of F11 | unchanged | as ST-1 | as ST-1, plus F13 and F14 equal their state at the PR-B merge commit |
| **ST-3** | after PR-C is merged (Gates 6–7) | the **PR-C merge commit**, and its tree | exactly F15 and F16 and record rows of F11 | unchanged | as ST-1 | as ST-2; F15 and F16 are checked by their own rules (10.4: `E0` equals `merged_at`; the binding file is consistent) |
| **ST-4** | after PR-D is merged (Gates 7–8) | the **PR-D merge commit**, and its tree | exactly F17–F20, F24 and record rows of F11 | unchanged | as ST-1 | as ST-3; F17–F20 and F24 are **not** registered-set files |
| **ST-4′** (optional) | Gate 8, if `main` has moved | a descendant of ST-4 declared in writing by G | only paths outside P | unchanged | as ST-1 | as ST-3 |

**Rules.**

1. **Declared approved changes never trigger S-1.** The expected state of a stage already contains every change of every earlier approved pull request. A difference between the live `main` and the **current stage** — not against ST-0 — in a protected path is an *undeclared* change and triggers S-1.
2. **Changes outside P** (for example a documentation file of another thread) that no approved PR declares trigger **S-1b**, not S-1: C stops, reports `git diff --name-status`, and G decides whether to declare a new stage baseline in writing (ST-0′ before PR-A, ST-4′ at Gate 8). Nothing proceeds meanwhile.
3. **How G verifies a stage without relying on C's table:** (a) read `merge_commit_sha`, `merged_at` and the parents from `GET /repos/aminshahsaheb/btc-signal-lab/pulls/<n>`; (b) `git log --first-parent --reverse 90062d29..origin/main` lists exactly the approved merge commits, in order, and no other commit except those that a written ST-0′ or ST-4′ declaration of G lists one by one, none touching a path of P; (c) `git rev-parse <commit>^{tree}` for the stage commit; (d) `git diff --name-status <previous stage>..<stage>` equals the approved file list; (e) `git show <commit>:<path> | sha256sum` for each of the 13 frozen files (11 identical to E.1; the two workflows as the table says) and for every registered-set file against the commit that introduced it.
4. **The stage record** (written into the gate report, never into a repository file) holds: stage name, merge commit SHA, tree SHA, `merged_at`, approved head SHA, the two parents, the approved file list, and the hashes of (e).
5. **Why not a hard-coded list of expected SHAs:** the merge commits do not exist yet. A plan that wrote them in advance would be inventing them. The approvals name them.

### 14.2 Commit order inside PR-A

| # | Commit | Files | Why this order |
|---|---|---|---|
| 1 | Approved plan, unchanged | F12 | Docs only; shows exactly what was approved |
| 2 | REG2 evaluator and hash file | F1, F2 (line for F1) | The core artefact; F-2 and F-5 tested first |
| 3 | REG2 evaluator tests | F3 | Needs F1 |
| 4 | Binding script and its tests | F5, F6 | Independent of F1 except the hash file line |
| 5 | Recording runner and its tests | F21, F22 | Needs F1; RUN-1 to RUN-10 compare it with F1 |
| 6 | Frozen-behaviour characterisation tests | F23 | Needs only the frozen modules; DI-1 to DI-10, CMP-1 to CMP-8 |
| 7 | Registration tests | F4 | Tests F1–F3, F5, F21 and the workflows |
| 8 | REG2 workflows | F7, F8, F25 | Need F1, F2, F5, F21 |
| 9 | Old-workflow block | F9 (and F10 if U9 approved) | Small, isolated, separately reviewable |
| 10 | Hash file refresh, inventory, documentation status | F2 (lines for F5 and F21), F11 | Last, because it records the final hashes |

Each commit leaves `check_all.sh` runnable; only the head must be green.

### 14.3 What C never does

C does not merge, close, reopen or delete anything; does not push to `main`; does not force-push or rewrite history; does not dispatch any workflow; does not post, edit or paraphrase D1 to D11; does not change repository settings, **Actions settings** (D9 to D11 are performed by the owner; C only reads the state) or secrets; does not touch `btc-decision-engine`; does not edit a frozen file; does not run market-data code; does not commit after reporting a head SHA for review (a fix is a new head, and a new report); does not call any pull request approved, any plan approved, or REG2 registered before the corresponding record exists.

---

## 15. Risk and unresolved register

### 15.1 Risks

Severity: **High** = could invalidate the registration or the verdict; **Medium** = could mislead or delay; **Low** = cosmetic or accepted. Blocking status says what the item blocks.

| ID | Description | Evidence | Sev. | Effect | Mitigation | Owner | Reviewer | Blocking status |
|---|---|---|---|---|---|---|---|---|
| R-P203 | **P2-03.** The label names three different findings in `SETUP`; the evaluator one (refuse a finite return carrying a thin or unpriced flag) was fixed in commit `63acf42` of 2026-12-02. No P2-03-specific review record and no independent mutation re-run exist; the whole evaluator blob was approved by G at head `0a1b7b00…` (relayed) | `SETUP` L90, L93, L94; `EVAL` L215–218; `TESTS` L171; `RECON` L38–41; Appendix A | Medium (wording), Low (code) | A reader may think an unreviewed fix is in the evaluator, or may mix the three findings | REG2 copies the evaluator unchanged (F-2); Appendix A states exactly what is and is not known; the Stage 0 wording "not independently reviewed" is corrected there | C | G | Does not block the plan; **open** until G confirms Appendix A |
| R-OLDWF | The old official workflow `run-trend-eval.yml` could be dispatched and, after the first window closes, would print an "official" verdict from an invalid E0. Protection is **layered**: (1) the unconditional failing first step F9 on `main`, fail-closed and version-controlled; (2) D10, the owner's disabling in the Actions settings (documented behaviour: a disabled workflow does not respond to its triggers — VERIFIED, 3.3) | `WF-EVAL`; `E0.txt` L1–4; 3.3; sections 9.1, 9.5 | High | A verdict from a non-registered attempt could be taken as official | F9 with W-1 to W-6; D10 performed by the owner, state read by C and G at every Gate 0; **the protection is called complete only if both layers hold; if the owner declines D10 it is not called complete or fail-closed** and this risk stays open | C (F9), O (D10) | G | **Blocks PR-B** until PR-A is merged; D10 recommended before Gate 3, not a condition of registration |
| R-E0AMB | E0 is defined as "the merge instant" and "the merge time of that very commit"; commit time and API `merged_at` differ by 1–2 s | `PREREG` L15, L74; section 10.2 | High | Two readers could compute different E0 and different window ends | E0 = API `merged_at` (10.1); C-F; binding check (10.4) | C | G | **Blocks PR-B** |
| R-STRICT | Strict missing data: one uncounted day makes the window INCONCLUSIVE; no imputation, no previous-price substitution, no silent dropping | `PREREG` L19, L23, L49; D3, D5 | High | A correctly registered evaluation can still end INCONCLUSIVE. This plan does not estimate the probability and does not soften the rule | D3 and D5 recorded by the owner; the diagnostic lists causes; any recovery policy is a new version | O | G | Not blocking; **owner must accept** (D3) |
| R-DAYREP | The evaluator reports uncounted days by cause counts only; the owner's D3 requires cause, source and asset per day **of the exact input of the official run**; a diagnostic on a later download would not meet it | `ROADMAP` L137; `EVAL` L224; `V1` L115–152; section 12.1 | High | The final report could not meet D3, or would explain a different dataset | Recording runner F21 + snapshot artifact + offline replay F17 (section 12); merged before the first possible official run; D3 is **not** claimed guaranteed until G accepts F21 and F17 and the first run completes with a complete snapshot (12.3.7) | C | G | **Blocks PR-A** (F21, U13) and **Gate 8**, not registration |
| R-HASHBIND | Hash and version binding gaps: the old workflow hash is not pinned in the prereg (M8); the evaluator cannot prove `E0` equals the merge time; the prereg and the code could drift after registration; **the official path now includes a runner whose hash must be pinned too** | `PREREG` L20, L78–83; M8; section 12.3.5 | High | A changed workflow, evaluator, runner or prereg could run as "official" | REG2 pins evaluator, binding script, **recording runner**, workflow and blocked old workflow in the prereg; F-10, F-17, W-9; binding check 6 and 8 | C | G | **Blocks PR-B** |
| R-RULESET | The ruleset "Protect Main" (id 26493235) requires 0 approvals, has no bypass actors, allows every merge method | API read 2026-12-08; section 3.1 | Medium | Any admin can merge without a review; a squash can replace the approved SHA (PR #48) | Procedure: exact-SHA approvals, merge commit, no auto-merge; binding check 5 refuses a non-merge-commit registration. Raising required approvals is `D-RULESET-1`, an owner setting; with a single owner account a required approval may not be workable, so the choice is the owner's | O | G | Not blocking; owner informed |
| R-NOCHECKS | No required status checks | API read 2026-12-08 | Medium | A pull request can merge with red CI | Gate criteria require green CI and G's review; adding required checks is the owner's setting | O | G | Not blocking; owner informed |
| R-STALE | Stale branches carry copies of old workflows; the snapshot workflow (push-triggered) and the D_min analysis workflow (push-triggered, file only on the preserved branch) could start from a push on such a branch; stale references in documents (M1, M2); whether a disabled state covers branch copies of a workflow is **NOT VERIFIED** (3.3) | `git branch -r`; `WF-SNAP` L42–50; M1, M2, M11; 3.3; section 9.5 | Medium | A push on a stale branch can run an old workflow | D9 and D11 by the owner; F10 optional on `main` (U9); REG2 branches not named `research/trend-setup-*`; `RUN_REQUEST_V1.txt` and `DMIN_ANALYSIS_REQUEST.txt` untouched; no deletion; the protection is **not** called complete for branch copies | C, O | G | Not blocking registration; **D9, D11 and U9 open** |
| R-REPRO | Reproducibility limits: exchange data can differ between two retrievals; the frozen loader stores no raw response; numpy and Python are pinned but runner images change; official artifacts are kept 90 days | `V0` L29; `V1` L115–152; `WF-EVAL` L85 | Medium | A later rerun may not reproduce an earlier run; evidence may expire | Per-coin data hashes in the report; **the exact input of the official run is recorded by F21 and replayed by F17 — the diagnostic never re-downloads (12.3)**; outputs and snapshot copied into a documentation record (Gate 8, U14); no claim of exact reproducibility of exchange data | C | G | Not blocking; stated |
| R-AUTHOR | All tests are written by the author of the code and are synthetic; mutation counts are author-reported; the old 61-bug harness is not in the repository | `TESTS` L1; `RECON` L41; 13.1 | Medium | Tests may share the author's blind spots | G's independent inspection (13.3); no claim that tests are evidence; disclosure C-C | C | G | Not blocking; stated in every report |
| R-IDENT | The session authenticates as the owner's login with admin rights | API `GET /user`; section 3.1 | Medium | Comments, merges and dispatches by the session would be indistinguishable from the owner's | C never posts decisions, merges or dispatches; G reads the record; owner reads the Actions log | C, O | G | Not blocking; procedural |
| R-WRITE | **Write access is full trust.** Any person, app or token with write access can run code of its own in this repository, by changing a workflow (F20 included) on another ref and dispatching it, or by pushing a new workflow. That code gets a `GITHUB_TOKEN` with the permissions it declares and can read the repository secrets. The default token setting of the repository is a default, not a limit | GitHub documentation: "Anyone with write access to a repository can modify the permissions granted to the `GITHUB_TOKEN`", "Any user with write access to your repository has read access to all secrets configured in your repository" and "To configure an environment in a personal account repository, you must be the repository owner". Seen on 2026-12-27: a GitHub App installation holds `admin` and `push` on this repository (reported by G), and the working session of C acts as the owner with `admin` rights (R-IDENT). The owner of the repository is a user account (API, 2026-12-28) | High | Changes to unprotected refs, releases or other data of the repository; a leaked secret; a change to `main` needs only a pull request (R-RULESET). The guard of F20 stops mistakes only; AC-R8 only keeps the output of such a run out of the record and takes nothing back | No file of this plan prevents it. Every identity with write access is treated as fully trusted. Before O accepts this, he lists for himself every person, every GitHub App installation and every token or tool that can push or change a workflow, and, by name and scope only and never a value, the secrets of three levels: (1) repository secrets; (2) environment secrets: every environment of the repository, the names of its secrets, its required reviewers, its allowed branches and tags, whether administrators may bypass its rules, and any other protection rule; (3) organization secrets: none reaches this repository while its owner is a user account; if it moves to an organization, the organization secrets that it may use are added. O withdraws the access of any identity that he does not trust, and states that no secret which a trusted identity can reach is one that it must not use. An environment secret is kept from a writer only by a rule that stops an unapproved job, and only while that rule stands: whatever acts as the owner can change it (R-IDENT). The list is not committed: this repository is public. The default token permission stays read-only (this limits only workflows that declare nothing) | O | G | Open until O states in writing, at Gate 1, that his list is complete and that he accepts the risk |
| R-COMP2 | Comparator 2 forward-fills **every** missing open, internal gaps included, and releases the accumulated change in the resumed-open interval; it reads as a previous-price carry. The effect on `MDD_hold`, the `D_min` test and the Step 2 ratio is **not established** and may go either way; the attempt-1 sentence that it favours the benchmark was written for the terminal case only | `PREREG` L23; `V1` L230–238, L292–306; section 5.1; M6, M10; author-run experiment 2026-12-12 | High | Conflict with the "no previous-price substitution" invariant if read literally; a benchmark number that depends on an undisclosed convention | D8 (**proposed**) asks the owner to accept the convention **exactly as coded**; C-J states it exactly and drops the unsupported claim; every event is listed by the diagnostic when it returns `RECONCILED` (12.2); CMP-1 to CMP-8; the convention is not changed | O | G | **Blocks PR-B until the owner posts D8** (U4, U15); if the owner does not accept it exactly: **stop S-20** |
| R-GAP | **Internal data gaps.** A coin may miss up to 5 days (`MAX_MISSING_DAYS`) and still load. On every day on which the rule or comparator 1 holds that coin the day is UNPRICED and the window is INCONCLUSIVE; comparator 2 carries instead. A gap can therefore decide the verdict word or move the benchmark numbers without any error message | `V1` L144–146, L230–238, L286–288; section 5.1; 13.2A (DI-3, DI-10) | High | An INCONCLUSIVE window, or a benchmark number shaped by a carry | The strict rule is unchanged (D3, D5); the diagnostic lists every gap, carry and resumed open from the exact input; CMP and DI tests; no recovery policy is proposed | O | G | Not blocking beyond D3 and D8 |
| R-REGGAP | Between PR-B's merge and PR-C's merge the registration is complete but `E0_REG2.txt` is absent (**formerly R-GAP**) | section 10.3 | Low | None: no evaluation is possible for about a year; the window is defined by E0 | Binding check refuses a registered-set change; PR-C opened promptly | C | G | Not blocking |
| R-SNAP | The old snapshot workflow can print the attempt-1 forward paper track (peeking hazard) and, being push-triggered, can start from a stale branch | `WF-SNAP` L42–50; 3.3; section 9.5 | Medium | A glance at a forward record before registration | D9 (owner, Actions settings); F10 on `main` if U9 is approved; the standing rule; the protection is **not** called complete if D9 is declined or if branch copies are not covered (NOT VERIFIED) | C, O | G | **D9 and U9 open** |
| R-NOHARNESS | The seeded-bug harness behind "61 and 28" is not reproducible | `RECON` L41; Q4 | Medium | Weaker evidence of evaluator robustness than attempt 1 suggested | Disclosure (C-C); no new harness before registration; G's inspection | C | G | Not blocking |
| R-CLOCK | Local Tehran time (UTC+3:30) and UTC dates differ for part of each day | section 10.8 | Low | Misreading the E0 date | UTC everywhere; merge away from the date change | O | G | Not blocking |
| R-API | The binding check depends on the GitHub API being reachable and unchanged in shape | section 10.4 | Low | An outage blocks the official run (fail closed) | Retry later; no fallback that weakens the check | C | G | Not blocking |
| R-DATA | The loader can fail during the official run (host blocked, rate limit, an excluded coin) | `PREREG` L20; `EVAL` L88–95, L444–446 | Medium | The run stops as an infrastructure failure before any return is computed | Reported as it is; whether and how it may be re-run is **U5** | O | G | **U5 open** |
| R-WINNC | `WINDOW_NOT_COMPLETE` is a status when the grid does not reach the end; the prereg does not say what follows | `EVAL` L18, L261, L310; `TESTS` L121 | Low | Unclear whether a later unchanged rerun is allowed | **U1** | O | G | **U1 open** |
| R-RELAY | Reviewer approvals reach the repository only through the owner's relay, not as GitHub reviews | `RECON` L36–41 | Medium | The record of approval is as strong as the owner's relay and the quoted lines | Quote the verdict lines and the exact SHA in the prereg history and in each report | O | G | Not blocking; stated |
| R-SELFREF | The prereg names its own PR number and states a registration status inside the text that becomes the registered text | section 10.4; C-G, C-K | Low | Circular wording | Status wording is conditional ("becomes the registered text only if PR-B is merged by merge commit"); `REG2_REGISTRATION_PR` is checked by F-11 and binding check 3 | C | G | Not blocking |
| R-MISMATCH | Mismatches found in the sources: M1 to M12 | section 3.2 | Medium | Stale or contradicting statements | Each has a stated handling in 3.2; M6 and M10 are open (R-COMP2); M12 is documented (R-DI) | C | G | Not blocking except M6 and M10 |
| R-CLAIM | A PASS could be read as validation of the strategy | `PREREG` L36, L66 | Medium | Over-claiming | PASS is labelled "risk-control result" or the preregistered wording only; Trend v1 stays UNPROVEN; no profit promise | C, O | G | Not blocking |
| R-RUNNER | **The recording runner F21 sits in the official path** (class O). A bug in it could alter the official run; it is new code that attempt 1 did not have | section 12.3.2; F21 spec | High | A changed or failed official run caused by instrumentation rather than by the frozen evaluator | Exhaustive and short code boundary; RUN-1 to RUN-10 (evaluator-direct against via-runner, byte for byte); G reads every line and runs its own differential check (13.3 item 9); registered set; a crash before `main` leaves no verdict; no instrumentation inside F1 | C | G | **Blocks the PR-A build** (Gate 2) until U13 is answered, and **blocks the PR-A merge** (Gate 3) until G has reviewed F21 line by line in the exact head and run RUN-1 to RUN-10 itself |
| R-BASE | Baseline drift: `main` can move between gates (other work, merges by the owner); revision 1 compared every gate with one baseline, which contradicted the plan | section 3.1; 14.1A | Medium | A false S-1 stop on a declared change, or an undeclared change in a protected path going unnoticed | Per-stage baselines (14.1A); S-1 for undeclared changes in protected paths, S-1b for other unplanned changes; Gate 0 before every gate; G recomputes the stage record | C | G | Gate 0 of every gate |
| R-DI | Data integrity: malformed exchange data are refused fail-closed, but most cases had no test (13.2A) and one input shape (M12) escapes the loader's own exception handling | section 13.2A; M12; `V1` L122–123, L141 | Medium | An official run could abort without a verdict; a case nobody tested could behave unexpectedly | DI-1 to DI-10 characterise the frozen behaviour (no code change); RUN-2 covers M12 through the runner; U5 for retry | C | G | **PR-A acceptance** (every case mapped to a named test); not blocking registration |

### 15.2 Open questions for G and O

| ID | Question | Options and the plan's recommendation | Decides | Blocks |
|---|---|---|---|---|
| U1 | What follows a `WINDOW_NOT_COMPLETE` status (the data grid does not reach the exclusive end although the day after has closed)? | (a) it is an infrastructure outcome and an unchanged rerun is allowed later; (b) it closes the window. **Recommendation (a), written into the REG2 prereg as a clarification, never as a relaxation of coverage** | G, O | PR-B text |
| U2 | May PR-A start before the owner has posted D1 to D8? | PR-A has no registering effect and the decisions are posted in PR-B (Gate 4). **Recommendation: yes** | O | Gate 2 |
| U3 | Merge method for PR-A and PR-C | **Recommendation: merge commit for all registration pull requests** (preserves the exact approved head; the PR #48 squash lesson); PR-B is mandatory | O | Gates 3, 6 |
| U4 | Wording of D6, D7, D8 (section 6.3) and whether D8 is wanted | The wording is proposed by this plan. **D8 asks the owner to accept comparator 2 exactly as coded** (5.1). Changing the convention would change the evaluation method and is a new version, so the alternative to D8 is not a different convention inside REG2 but a stop (S-20). **Recommendation: post D8 as worded, after G has confirmed that the wording equals the code (U15)** | G, O | PR-B (Gate 4) |
| U5 | May an official evaluation that stopped as an infrastructure failure before computing any return (loader exclusion, host failure, binding failure) be re-run unchanged, and how is each attempt recorded? | **Recommendation: yes, unchanged, only when no result was produced; every attempt and its log is recorded; this is not a Data Recovery Policy and lowers no criterion (D5)** | G, O | PR-B text, Gate 8 |
| U6 | The sentence "no forward outcome was computed or inspected" in C-B | Include only if supported; the Actions record cannot show what a person looked at. **Recommendation: write only the verifiable facts (no official run ever; no post-E0 snapshot run; the D_min run's input ended before E0) and omit the sentence unless the owner confirms it in his own words** | G, O | PR-B text |
| U7 | Diagnostic cause and event taxonomy (12.2: `THIN`, `UNPRICED_*`, `OPEN_ABSENT_*`, `COMP2_NOT_FINITE`, `COMP2_CARRY_INTERNAL`, `COMP2_RESUMED_OPEN`, `COMP2_CARRY_TERMINAL`, `COMP2_BASE_CARRIED`, `EARLY_CLOSE_DROPPED`) and an optional rehearsal on a past window with real data | Taxonomy as proposed unless G changes it; rehearsal **not** proposed; if wanted it needs explicit approval because it is a research workflow in the quiet period | G, O | PR-D |
| U8 | Binding check as a workflow step or inside the evaluator | **Recommendation: workflow step**, so that F1 stays an identity-only copy (F-2) | G | PR-A |
| U9 | Neutralise `run-trend-setup-v1.yml` on `main` (F10) with the same unconditional block step as F9, as the version-controlled complement of the owner's D9 | **Recommendation: yes** (fail-closed in the repository, independent of any setting); otherwise rely on D9 and on the standing rule not to touch `RUN_REQUEST_V1.txt` | O, G | PR-A |
| U10 | Add a comment line above the block step in F9 to correct the stale header comment | Recommendation: no (keeps "one inserted step"); the step name carries the correction | G | PR-A |
| U11 | Keep the defensive check `GITHUB_WORKFLOW_SHA = GITHUB_SHA` in F7 | Recommendation (review of revision 2): no equality gate; record both values and verify the Git blob of F7 at `GITHUB_WORKFLOW_SHA` and at the run's `head_sha` | G | PR-A |
| U12 | Mechanism that gives the diagnostic the **exact input of the official run** (finding "diagnostic data identity") | **Not optional.** Recording runner F21 + snapshot artifact + offline replay F17 + separate diagnostic workflow F20 (12.3). G decides details only (artifact names, schema, tests); a re-download is rejected | G | PR-A, PR-D |
| U13 | Accept class **O** — the recording runner F21 inside the official path (R-RUNNER) | **Recommendation: accept**; it is the only design in which D3's per-day listing refers to the input that produced the verdict. If rejected: S-21 — D3's per-day listing cannot be promised from the same input, and D3 would have to be re-worded by the owner | G, O | PR-A (Gate 2) |
| U14 | Retention and archival of the snapshot artifact (size not measured; artifact retention 90 days) | (a) copy the official outputs and the snapshot into a documentation record after the run, if the measured size is acceptable; (b) run the diagnostic within the retention window; (c) store elsewhere at the owner's choice. **Recommendation: (b) always, plus (a) if the first measurement allows it** | G, O | closure of Gate 8 |
| U15 | Does the REG2 text (C-J) and the D8 wording describe the frozen comparator-2 code exactly? | G confirms by reading `_ffill` and the end of `paper_track`, CMP-1 to CMP-8 and one hand-derived case (13.3 item 11) | G | PR-B (Gate 4) |

None of these changes a frozen rule, number, universe, cost, window or the missing-data policy.

---

## 16. Exact acceptance criteria

A criterion is met only when the named evidence exists and is quoted with the exact SHA or hash it concerns. **CI success, author tests, author mutation counts and C's own statement are never sufficient for acceptance by themselves** (13.1): every pull-request criterion set also needs G's approval of the exact SHA after the checks of 13.3. Status words: PASS, FAIL, BLOCKED, NOT VERIFIED, NOT STARTED.

### 16.1 This plan (Gate 1)

| ID | Criterion |
|---|---|
| AC-P1 | G's approval names the SHA-256 of this file and states that no blocking finding is open |
| AC-P2 | O's approval names the same SHA-256 |
| AC-P3 | Each of U1 to U15 is answered by every party named in its `Decides` column (an item naming O needs O's own written answer or his explicit statement that the recommendation stands; an item naming G and O needs both), or an item that blocks only a later gate is deferred to that gate in writing (D8 and U15: Gate 4; U13: Gate 2; U14: Gate 8) |
| AC-P4 | The file is byte-identical to the approved SHA-256 at the moment PR-A is created (its first commit) |
| AC-P5 | O's written `GO-PR-A` names the same SHA-256; plan approval alone does not authorise the PR-A build |

### 16.2 PR-A (Gates 2 and 3)

| ID | Criterion |
|---|---|
| AC-A1 | `git diff --name-status <base>..<head>` lists only F1 to F12, F21 to F23 and F25 (F10 only if U9 is approved) |
| AC-A2 | The 11 permanently frozen files of Appendix E.1 are unchanged; `run-trend-eval.yml` (and `run-trend-setup-v1.yml` only if U9) differ from baseline only by the declared inserted step (stage ST-1, 14.1A) |
| AC-A3 | F-2: reverse substitution of F1 reproduces `d2a024f0…755e0`; the substitution map has exactly the declared rules and counts |
| AC-A4 | F-3 and F-4: forward substitution of `TESTS` equals F3; at stage A the 68 tests other than the two hard-coded stage-A ids pass |
| AC-A5 | B-1 to B-25 and E-1 to E-8 pass; each check of 10.4 has a matching mutation recorded as failing its test |
| AC-A6 | W-1 to W-12, W-14 and W-15 pass; the frozen `WorkflowConsistency` tests pass against the edited old workflow (W-5) |
| AC-A7 | `scripts/check_all.sh` passes; the inventory lists every new file |
| AC-A8 | No `E0_REG2.txt`, `REG2_BINDING.txt`, REG2 prereg or `D_MIN_REG2.txt` exists in the PR (F-12, F-15) |
| AC-A9 | G's approval names the PR-A head SHA after the independent inspection of 13.3; O's approval names the same SHA; the head is unchanged at merge; the merge is a merge commit without auto-merge |
| AC-A10 | After the merge, `main` contains exactly the approved changes (tree comparison) and no workflow has been dispatched |
| AC-A11 | RUN-1 to RUN-10 pass, G's own differential run of the runner agrees byte for byte (13.3 item 9), and G has read F21 line by line against its code boundary |
| AC-A12 | DI-1 to DI-10 and CMP-1 to CMP-8 pass **on the frozen code unchanged**; every data-integrity case of 13.2A is mapped either to a named existing test (file and line) or to a new test; no frozen file or test is edited |
| AC-A13 | F-5 (three lines) and F-17 (registered set contains F21–F23 and none of F17–F20 and F24) pass; U13 is answered |
| AC-A14 | After the merge, stage ST-1 is recorded (14.1A) and equals the approved file list |
| AC-A15 | D9 to D11: the owner's record (or his explicit refusal) exists and C's read of the three workflow states is quoted with its UTC time. This is **not** a condition of the merge, but the report must say truthfully whether the protection is complete (9.5): a state other than `disabled_manually` means "not complete" |
| AC-A16 | W-16 (F25) passed on the exact approved PR-A head with the pinned upload action, as attempt 1 and after one re-run by O as attempt 2, the step-log check included. G reads both from the API, not from a status badge: `path` is F25, `head_sha` is the approved head, `head_repository` is this repository, `event` `pull_request`, `conclusion` `success`. Run id and attempt are recorded, and G has checked the log of attempt 2 |

### 16.3 PR-B (Gates 4 and 5)

| ID | Criterion |
|---|---|
| AC-B1 | D1 to D8 exist as eight separate comments by the owner, word for word as in 6.3 (D8 in the wording that G confirmed against the code, U15); the prereg quotes each with URL, author login and UTC `created_at`; F-11 passes |
| AC-B2 | The PR changes only F13, F14 and inventory rows; F-8 to F-10 and F-12 pass, and all 70 tests of F3 pass |
| AC-B3 | Every hash in the prereg §10 equals the file on the merged `main` of PR-A (evaluator, binding script, recording runner, REG2 workflow, blocked old workflow, V1, V0, hash files) |
| AC-B4 | G's approval names the PR-B head SHA; O's approval names the same SHA; C reports the head unchanged; the Draft was marked ready by O; merged by merge commit, no auto-merge |
| AC-B5 | After the merge, C and G independently read the same `merged_at`, merge commit SHA and second parent from the API |

### 16.4 PR-C (Gate 6)

| ID | Criterion |
|---|---|
| AC-C1 | `E0_REG2.txt` `E0=` equals the `merged_at` of AC-B5 to the second; it is later than the attempt-1 E0 |
| AC-C2 | The three ends equal 00:00:00Z of the E0 date plus 12, 24 and 36 calendar months, recomputed by G by hand |
| AC-C3 | `REG2_BINDING.txt` holds the seven fields of 10.4; the read-only run of `verify_reg2_binding.py` against the real API passes for C and for G |
| AC-C4 | No file of the registered set changed since the merge commit of PR-B (check 8) |
| AC-C5 | G's and O's approvals name the PR-C head SHA; merged by merge commit |

### 16.5 PR-D and readiness (Gate 7)

| ID | Criterion |
|---|---|
| AC-D0 | G's approval names the PR-D head SHA after 13.3 item 10; O approves the same SHA; the head is unchanged at the merge; merge commit; no auto-merge |
| AC-D1 | D-1 to D-25, W-13 and E-8 pass; the diagnostic prints no return or statistic (D-3), passes the network checks of D-12, and refuses a snapshot that does not reconcile (D-13 to D-19) |
| AC-D2 | The diagnostic is outside the registered set and not imported by the evaluator or the REG2 workflow |
| AC-D3 | PR-D is merged before the earliest evaluation instant; STATUS and ROADMAP state the real dates computed from the real `merged_at` |
| AC-D4 | The Actions list shows no research workflow run and no official run since E0 (quiet period) |
| AC-D5 | After the merge, stage ST-4 is recorded (14.1A) and equals the approved file list |

### 16.6 Gate 8 (official run)

| ID | Criterion |
|---|---|
| AC-R0 | Before the dispatch a written readiness record exists: the stage commit SHA (ST-4 or ST-4′), the result of the registered-set check, the state of the workflows, the statement that no official run for this step and evaluation instant exists (or its U5 record), G's written readiness naming that SHA, and O's written `GO-OFFICIAL` naming the step and that SHA |
| AC-R1 | The current time is at or after the earliest evaluation instant of the chosen step (10.7) |
| AC-R2 | The binding step printed its complete record and exited 0 |
| AC-R3 | The report shows `official run: True`, no label, the REG2 evaluator version, and the preregistered verdict word only |
| AC-R4 | The official outputs **and** the snapshot are copied, with their SHA-256, into a documentation record before the artifact retention ends (if U14 does not allow the copy, the record holds the SHA-256 values, the artifact ids and their expiry date) |
| AC-R5 | The official job log shows `SNAPSHOT_MANIFEST_SHA256=<hex>` and F21 exited 0; if it exited 3 the report says that D3 could not be met for this run and no download is used instead |
| AC-R6 | Exactly one of three cases is recorded, from the exit status of the `Official evaluation` step in the job log and the conclusion of the attempt. (a) Exit 0 and `success`: the diagnostic was run once for that run id and attempt with the manifest hash cross-check, its `RECONCILED` or `NOT RECONCILED` result is quoted as it is, and it printed no return or statistic. (b) Exit 3 (snapshot incomplete): the record states `NOT RUN — D3 UNMET` and the verdict stands as produced. (c) Anything else (another non-zero status, no status, or exit 0 in an attempt that did not conclude `success`): the failure of the official run is recorded on its own, as it is (U5 for a retry). In (b) and (c) F20 is not dispatched, so the diagnostic downloads nothing; official artifacts that exist are still copied and kept as AC-R4 and U14 say |
| AC-R7 | `step2-24` only: the record quotes those JSON fields and the `window:` line of the official 12-month report with its run id, attempt and artifact digest, and G and O confirm the extension condition in writing before the dispatch |
| AC-R8 | A diagnostic result is accepted only if G has read its run from the GitHub API, not from files of the run (the one line that the guard prints is the exception), and all of this holds: `id` and `run_attempt` are those of the diagnostic run record; `workflow_id` is the `id` that `actions/workflows/run-trend-diagnostic-reg2.yml` answers, and `path` is that file; `repository.id` and `head_repository.id` are those of this repository; `event` `workflow_dispatch`; `head_branch` `main`; `status` `completed`; `conclusion` `success`; `head_sha` is a commit of `main` (the compare endpoint answers `ahead` or `identical` for `<head_sha>...main`); and these blobs are the approved ones: F20 at `head_sha` and also at the `GITHUB_WORKFLOW_SHA` that the guard step of the run printed (G reads that line in the log of the run, and the diagnostic run record quotes it, so that it stays after the log expires; the two SHAs are not compared with each other); at `head_sha`, F17, F19, F24, `E0_REG2.txt`, `REG2_BINDING.txt` and every path of the registered set exactly as section 7.2 lists it. Approved means: for F17, F19, F20 and F24 the blob at the merge commit of the last approved pull request that changed them (PR-D unless a later reviewed one); for the registered set the blob at the PR-B merge commit; for `E0_REG2.txt` and `REG2_BINDING.txt` the blob at the PR-C merge commit. G takes the merge commits from the pull requests in the API. A missing value or a difference: the record states `DIAGNOSTIC NOT ACCEPTED`; the verdict is not affected |

---

## 17. Explicit stop conditions

On any of these, C **stops, changes nothing further, reports the condition and waits**. None is repaired by editing a frozen file or by lowering a rule.

| ID | Condition |
|---|---|
| S-1 | At any Gate 0 a **protected path** (14.1A) differs from the expected state **of the current stage**: a frozen hash differs from the stage table, a registered-set file differs from the merge commit that introduced it, or `main` contains a change in a protected path that is not in the approved file list of a merged pull request. A declared, approved change never triggers S-1; an undeclared one always does |
| S-1b | `main` moved by a change **outside** the protected paths that no approved pull request declares: C stops, reports `git diff --name-status`, and waits for G to declare a new stage baseline in writing (ST-0′ or ST-4′) |
| S-2 | Any approval does not name an exact SHA or SHA-256, or names a different one than the object under review |
| S-3 | A file changes after the approval that named its hash (the approval is void) |
| S-4 | The PR head differs from the approved SHA at the moment of merge |
| S-5 | Any proposed change touches a rule, number, threshold, universe, cost, window, coverage criterion, comparator, bootstrap parameter, selection, entry, exit or missing-data policy: it is a new version or a new hypothesis, not REG2 |
| S-6 | F-2 or the independent diff finds any difference in F1 outside the declared substitutions |
| S-7 | The old-workflow block cannot satisfy the frozen workflow tests without editing a frozen test |
| S-8 | A registration pull request is squash-merged, rebase-merged, or set to auto-merge |
| S-9 | Any of D1 to D8 is missing, reworded, or not posted by the owner (D8 only in the wording of 6.3 that G confirmed against the code) |
| S-10 | The two independent reads of `merged_at` differ, or the API does not return it |
| S-11 | The REG2 E0 would equal or precede the attempt-1 E0, or a registered-set file differs from its state at the merge commit of PR-B |
| S-12 | The binding check refuses at any time (it is never worked around) |
| S-13 | Any evaluation, snapshot, rehearsal or other research workflow would run, or any forward data would be looked at, before the earliest evaluation instant |
| S-14 | A secret, a credential, a live exchange request or an order appears in any step |
| S-15 | Repository access is lost or refused (403): it is not circumvented |
| S-16 | A request touches `btc-decision-engine`, a branch deletion, a history rewrite, a push to `main`, or a repository setting |
| S-17 | A reviewer relay is inconsistent with the record (for example an approval naming a different SHA) |
| S-18 | The ruleset, the default branch or the Actions settings change between gates **other than the declared disabling of D9 to D11**: Gate 0 is repeated and the plan is re-reviewed. A change that **re-enables** one of the three disabled workflows is a stop |
| S-19 | A new mismatch is found in the registered text: back to Gate 1 |
| S-20 | The owner does not accept the comparator-2 convention exactly as the frozen code implements it (D8), or asks for a different convention: REG2 cannot proceed as the same evaluation method; a changed convention is a new version or a new hypothesis (S-5) |
| S-21 | A same-input diagnostic cannot be shown: F21 or F17 is rejected by G or O (U13), a differential test fails, or the snapshot cannot be made complete. D3 cannot be promised; C does **not** substitute a re-download; the plan returns to Gate 1 |

---

## 18. Authorisation statement

**No implementation is authorised by this document.** It is a draft for independent review. It has **not** been approved by G and **not** approved by O. Until G has approved this exact file (named by its SHA-256) and O has approved it and has given the explicit go for PR-A, C will not: create a branch for REG2, write, commit or push any REG2 file, open any pull request, dispatch or edit any workflow, edit any frozen file, run any market-data code, or fetch any market data.

This document does **not** say that TREND-V1-REG2 is registered, that the first registration attempt was valid, or that Trend v1 is profitable, validated or proven. Trend v1 is **UNPROVEN**; no result and no profit is promised. An approval of this plan is an approval of a procedure, not of a strategy. The approval of this plan will be recorded in the approval messages (naming the SHA-256 of this file), not inside this file, because any change to this file voids the approval.

---

## Appendix A. P2-03

### A.1 The label names three different things

| Use | Where | Wording | What it is |
|---|---|---|---|
| (1) Evaluator finding of the fourth review | `SETUP` L90 (fifth-draft entry) | "P2-03 the evaluator did not refuse a finite return that carries a thin or unpriced flag" | A consistency guard in the evaluator's `window()`. Fixed 2026-12-02 |
| (2) Second-review finding | `SETUP` L94 (second-draft entry) | "P2-03 (buy-and-hold marking of a coin whose data ends)" | The comparator-2 marking convention (M6, D8): `paper_track` marks a coin whose open is missing at its last observed open (`V1` docstring of `paper_track`; test `test_trendsetup_v1.py` L444) |
| (3) First-draft list | `SETUP` L93 (first-draft entry) | "Not addressed here: P1-03, P1-04 (Strategy Tester), P1-05 (Zero-Pip workflow), P2-03, P2-04" | A list of items of a different review round that the first draft did not address |

The numbering restarts in each review, so "P2-03" is **not** a unique identifier. Any statement about "P2-03" in this plan names the use.

### A.2 The evaluator finding (use 1)

| Item | Fact | Evidence |
|---|---|---|
| Exact defect | Before the fix `window()` refused a calendar day with **no** return and **no** thin or unpriced flag, but did **not** refuse a day with a finite return that is **also** flagged thin or unpriced | pre-fix evaluator at commit `6376e00` (SHA-256 prefix `c244e08f…`; Git blob `c080c89705214aa5384c2008cd7499a40160099f`) has no "contradicts itself" check; the docstring change in `git show 63acf42` |
| Code change | Two docstring lines and `if int((fR & (thin \| unp)).sum()) or int((fRb & (thin \| unp_b)).sum()): raise ValueError("a calendar day has a finite return and also a thin or unpriced flag: the paper track contradicts itself")`, now `EVAL` L215–218 | commit `63acf4209ae8b9b0478c3fc4d497935efd743fe6`, 2026-12-02T15:54:55+03:30, "Trend v1 fifth draft: fixes for the fourth review …" (10 files changed) |
| Evaluator hash then and now | `2dbc13f4fcfe147207b2b2daa33b5e8ecdc7ffcb38077341320100616da19113` at the fix commit; `d2a024f0…755e0` now (after the sixth, seventh and eighth drafts) | `git show 63acf42:research/trend-setup/evaluate_trend_steps.py \| sha256sum`; `CODE_SHA256_EVAL.txt` |
| Test | `test_a_finite_return_with_a_thin_or_unpriced_flag_is_refused`, absent at `6376e00`, present at `63acf42` (62 evaluator tests at that commit), now `TESTS` L171 (70 tests) | `git show` of both commits; `TESTS` L171 |
| Reproduction | `SETUP` L90: "All reproduced on commit `6376e00` before any change" — an author statement, not an independent record | `SETUP` L90 |

### A.3 Review status — a precise statement (and a correction)

What the repository shows: G approved, as a whole, the head `0a1b7b00537e60e970553757bd8028f762bbaefa` with the scope "the evaluator and its tests (same Git blob at the code commit and at the head)", naming the evaluator hash `d2a024f0…`; that blob is the one on `main` today and it contains the P2-03 fix (`RECON` L38–41, relayed by the owner). `SETUP` L89 and L90 say that later review rounds raised other findings (a repository check, the report formatter) and did not re-raise this one; that is the author's own text.

What the repository does **not** show: any record in which G re-verified this particular fix after commit `63acf42`; any independent re-run of the mutation harness (`RECON` L41: the counts are "author-reported and were not independently re-run"); the reviewers' original messages (the repository holds only the relayed lines).

**Correction.** My earlier audit (Stage 0 report, 2026-12-06) said the evaluator-side fix was "not independently reviewed". That was too strong. The precise statement is: **the P2-03 evaluator fix is part of the evaluator file that G approved as a whole at head `0a1b7b00…`; there is no P2-03-specific review record in the repository, and the mutation evidence for it is author-reported.** Which review round first confirmed the fix is NOT IDENTIFIABLE from the repository.

### A.4 Remaining risk and whether REG2 needs it

| Question | Answer |
|---|---|
| Does REG2 need the fix? | It already has it: F1 is the same file under declared identity substitutions (F-2). REG2 changes nothing here |
| Remaining risk | The guard refuses a state that the real paper track never produces (the test builds it by hand: "the paper track would never write this"); it is a consistency guard, not a data rule; its tests are author-written and synthetic (R-AUTHOR) |
| Open items | G to confirm this appendix (R-P203). The two non-blocking reading notes of the evaluator review (`RECON` L43: a multi-line rehearsal label that contains the words `official run: True`; the wording that `main()` is the only production caller of the internal formatter with `official=True`) are **not** P2-03; REG2 does not apply them, because any change beyond identity voids the byte-copy proof; C-L discloses them |

---

## Appendix B. Reviewer decisions and where this plan implements them

| Decision | Content | Plan location |
|---|---|---|
| Q1 | REG2 allowed conditionally: same TREND-V1 hypothesis, no second slot; only if code and hash, the 26-coin universe, costs, Policy A, selection, entry, exit, missing-data policy and evaluation method are unchanged | sections 2, 5, 11.1 (rows 1–6, 13–17, 25), D6 |
| Q2 | Implement the binding check: `REG2_BINDING.txt`, `verify_reg2_binding.py`, permissions `contents: read` and `pull-requests: read`, twelve refusal tests | 7.3 F5, F6, F16; 10.4; 13.5 |
| Q3 | Flat file names | 7.1, 7.2 |
| Q4 | Option (i): reverse and forward substitution; 70 tests adapted; REG2 identity and registration tests; the old 61-bug harness is not reproducible and no new harness is built before registration | 7.3 F1, F3, F4; 13.2 (F-2, F-3); C-C |
| Q5 | No REG2 descriptive paper-track workflow | 7.4 |
| Q6 | Unconditional first step before checkout in the old official workflow, printing the reason and `exit 1`; tests that it is first and cannot be bypassed; the owner may also disable the workflow | section 9; W-1 to W-6; D10 (the owner's disabling, a second layer) |
| Q7 | PR-B order: Draft, owner posts D1–D5 (this plan: D1–D8; D9–D11 are operational protection decisions outside the registration text), URLs and times into the prereg, stop commits, report head SHA, review of that SHA, approval naming the SHA, head unchanged, merge commit, no auto-merge, read `merged_at`, only then PR-C | sections 8.1, 10.8, 14 (Gates 4–6) |
| Q8 | Text corrections A to E | 11.3 (C-A to C-E) |
| Q9 (raised by C, open) | Neutralise `run-trend-setup-v1.yml` in PR-A, as the version-controlled complement of the owner's D9 | U9; F10; W-10; D9 |

---

## Appendix C. NOT VERIFIED, limits and what this plan did not do

| # | Item | Status |
|---|---|---|
| 1 | Whether a workflow disabled in the Actions settings responds to its triggers (including `workflow_dispatch`) | **VERIFIED from official documentation** (3.3: "a disabled workflow does not respond to its triggers"; disabling keeps the file and cancels no earlier run). Evidence is the documentation, not a test run: a test would need a dispatch, which this plan forbids |
| 2 | Which version of a workflow file runs for a dispatch that names a non-default ref | NOT VERIFIED |
| 2a | Whether a disabled state covers **copies of the same workflow path on other branches** (the stale branches) | NOT VERIFIED (documentation silent); the plan does not call that protection complete (9.5, R-STALE) |
| 3 | Whether `GITHUB_WORKFLOW_SHA` and `GITHUB_SHA` always coincide on a dispatch from `main` | NOT VERIFIED (U11) |
| 4 | Independence of the reviewer approvals: they reach the repository only through the owner's relay | stated limit (R-RELAY) |
| 5 | The 472,260-case calendar sweep, the mutation counts (61, 28) and every test of this plan | author-run, **not independent** |
| 6 | Whether anyone looked at forward data after the first E0 | cannot be shown by the Actions record (U6) |
| 7 | Reproducibility of exchange data between two retrievals | limit (R-REPRO) |
| 8 | Who clicked "merge" or dispatched a workflow | cannot be shown mechanically (R-IDENT) |
| 9 | The historical D_min analysis: its F4 part | NOT VERIFIED; not evidence |
| 10 | Whether the first reviewer messages exist outside the owner's relay | not in the repository |
| 11 | The behaviour of the `if: always()` steps after the block step | expected from the file, not executed |
| 12 | Every piece of code and every workflow text proposed here, **including the recording runner F21, the replay diagnostic F17, the diagnostic workflow F20 and every new test** | **design only: nothing has been implemented or executed** |
| 13 | Size of the snapshot artifact of one official run | NOT VERIFIED (not measured: no market data was fetched); estimate only (7.3, F21; U14) |
| 14 | Behaviour of the job-log and artifact download by id with `actions: read` (F20), the zip layout written by `actions/upload-artifact`, and a second upload on a re-run | NOT VERIFIED (design; not executed) |
| 15 | The effect of the comparator-2 forward-fill on `MDD_hold`, on the `D_min` test and on the Step 2 ratio | **NOT ESTABLISHED**; may go either way (5.1) |
| 16 | Owner decisions D1–D11 and the acceptances U13, U14, U15 | NOT STARTED: none is made; none is posted by C |

Commands actually run while preparing this plan: read-only `git` and `gh api` GET calls, `sha256sum`, `grep`/`sed`, read-only web searches and fetches of GitHub documentation pages (3.3; the fetch tool returned stored copies), and author-run synthetic experiments with `python3 -I -B` on the frozen modules (the calendar functions on synthetic grids, section 10.6; comparator-2 forward-fill, section 5.1; data-integrity cases, section 13.2A). The experiment scripts live outside the repository. No market data was fetched, no workflow was dispatched, no repository or Actions setting was changed, and no repository file other than this plan was created or changed. For revision 3 and its correction list, C ran read-only `git` and `gh api` GET calls, read public documentation, ran author-run local experiments with no network and no market data, and applied the text changes with local scripts; no repository file was created or changed.

---

## Appendix D. Out of scope for this plan

Any strategy, evaluator or workflow implementation; any new market-data download; any new D_min analysis or F4 rerun; any strategy scoring or official evaluation; any new E0; any change of `D_MIN`; Zero-Pip v2 rescoring; `D-LIQ` and Forward Journal work; exchange integration and trade execution; any change in `btc-decision-engine`; branch deletion; merging to `main`; dispatching Actions; changing repository or Actions settings (D9–D11 are performed by the owner). `D-VENUE-1` stays `DEFERRED_NO_CAPITAL`.

---

## Appendix E. Hashes of the inspected files (baseline `main` `90062d29…`, read 2026-12-10; `main`, its tree and the open pull requests re-read live on 2026-12-12, 2026-12-13, 2026-12-14 and 2026-12-29, section 3.1)

### E.1 The 13 frozen files (section 5.2)

Eleven are permanently frozen; `run-trend-eval.yml` and `run-trend-setup-v1.yml` can change only by the declared edits F9 and (if U9 is approved) F10 (stage table, 14.1A).

| File | SHA-256 |
|---|---|
| `research/trend-setup/trendsetup.py` | `e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f` |
| `research/trend-setup/trendsetup_v1.py` | `c2289ef185cd2d75b09b43d3e7b239cb244e1f2b92cdfa23379c731740e9b9dd` |
| `research/trend-setup/evaluate_trend_steps.py` | `d2a024f072eee94e90a1ed1c4e2ef646841b8a5a7a34b518186863dbeea755e0` |
| `research/trend-setup/test_evaluate_trend_steps.py` | `47bff8bb0439d73a5f51834f7d492824229f0b66891e70b84d13619444fda932` |
| `specs/trend-setup/PREREG_TREND_STEPS_v1.md` | `1e4bd2c8ee927378ceb0c84c569fc215b928b33c6c6553a71a966e1c966ff569` |
| `specs/trend-setup/D_MIN.txt` | `d56cfd4e1ba388ed4031583e7643533d39f0d5af9fa04513c0926bfc22b184b4` |
| `specs/trend-setup/E0.txt` | `04dcf31b56d318333dd0b828201c13c80e86fc7edc5670352615bad1dfcfc995` |
| `research/trend-setup/RUN_REQUEST_V1.txt` | `ace6c3e65c4a48ff77d9739cd0169d4ce36469a86055d845eb0a1cdba6999936` |
| `research/trend-setup/CODE_SHA256_EVAL.txt` | `28e92fa7801835b53d40eb65fa7e0a92b2b50a1584ecc568ae42c1aad722d6cf` |
| `research/trend-setup/CODE_SHA256_V1.txt` | `07f06099589d15f83525b5e872f7f3ad518dd20c652b6b47fcb1f454080c4523` |
| `research/trend-setup/CODE_SHA256.txt` | `7b1db5ec0dbfb72ed786d346b1ac001d83398cffe196c9443cd93ff628c93661` |
| `.github/workflows/run-trend-eval.yml` | `eff3d240de790f66088cfbcf8b2992ebe4cb44235499972b26a635ccaeecf923` |
| `.github/workflows/run-trend-setup-v1.yml` | `c05f48f4d8301fcadff8f9264fd126cae3abd81444a9a82bc99d67f414b20f59` |

### E.2 Other inspected files

| File | SHA-256 |
|---|---|
| `specs/trend-setup/SETUP_TREND_v1.md` | `d53ae29fded19bba159d47e7bb942fe6f4d68847448c4332525fd6d4f66729a0` |
| `.github/workflows/verify-trend-setup-v1.yml` | `716214a33714132e37535d95ec0bd00b16d78f75be10810605fce454ec2f97b7` |
| `docs/reviews/2026-12-05-trend-e0-prereg-status-reconciliation.md` | `e144644c0ea88a0a34088a727fe24472708b5540cdf72b4864c70cb15b992a2f` |
| `docs/reviews/2026-12-05-current-state-audit.md` | `a78cbc29d4824eadbc789879d3f995881c2cfa4001bfdc391006eca28ef6637b` |
| `docs/reviews/2026-12-05-trend-dmin-analysis.md` | `c7ddc9c290ed0bbf300a274548a36874aa96e0292662c8fba5ea2831d861f9ed` |
| `docs/ROADMAP.md` | `eed7c42ada11597e7870757eee9c3f8d061856be290d88f7c38a55d9a198b6bd` |
| `docs/STATUS.md` | `69d573dff71438e987203327833a3982edb52dce98af386ab08246a23be431ee` |
| `docs/EVIDENCE_LEDGER.md` | `9172070d21545ece23b13648bd32033ac2575e66b6033c21853cd8651426a4e4` |
| `docs/INDEX.md` | `9e937b419572c6980e5c262760ec7153cb163accf785dce3ef4b693e896eacd9` |
| `docs/FILE_INVENTORY_SHA256.csv` | `49760426fb45c2332feb85374109ddc469c49bbb3e5bcd2db7edb282cf44ed85` |
| `research/trend-setup/test_trendsetup_v1.py` | `a1ef2195a35a8c62976cb72396c8cf2a304de2fd9acd77467a659f4613b9dece` |
| `research/trend-setup/test_trendsetup.py` | `70f5ed702a58b14033a41cdd262ec8f039d22a7aa9d7bf4aacc43085d4cbc1c4` |
| `research/trend-setup/REHEARSAL_E0.txt` | `64c2ac7793079da382230d2c5331ba2d672efef719bb290797ac54187218591b` |
| `research/trend-setup/REHEARSAL_D_MIN.txt` | `d56cfd4e1ba388ed4031583e7643533d39f0d5af9fa04513c0926bfc22b184b4` |
| `scripts/check_all.sh` | `292461325f61cbfbe75c1b8d2a9542b556b9dd96f72cf57ef888d7e0bddf1f57` |
| `scripts/generate_inventory.py` | `93e68ee02c0562471e07e56d95ec784fd0e22bef56f8affec5538fb1ab8beb2c` |
| `scripts/check_docs.py` | `7ef7e8af54166eca6173b78843a3bfbe0f630121b20ecc33f6d36e22e7b2a3da` |

### E.3 Git objects

| Object | Value |
|---|---|
| `main` commit (baseline) | `90062d2987157804feaec81d871ff2839e2eb0f9` |
| tree of `main` | `fa0767498bb9470e2c3db274545f893956570216` |
| parent of the squash commit | `51f731f1fda5f4178268f679d62c685b0ed8502f` |
| PR #48 approved head (tree identical to `main`) | `a6574821d08adf6e73ee5dd5510f739f3a54b900` |
| Evaluator-review approved head (relayed) | `0a1b7b00537e60e970553757bd8028f762bbaefa` |
| P2-03 fix commit | `63acf4209ae8b9b0478c3fc4d497935efd743fe6` |

The new REG2 files (F1–F25) have **no hash yet**: nothing is implemented. Each hash will be recorded in the approval of the pull request that introduces the file and in the registered files, never in this plan.

The hash of this plan file is **not** written inside it (a file cannot contain its own hash); it is printed in the delivery report and must be quoted in every approval.
