# Trend Setup v1: E0 and preregistration status reconciliation — 2026-12-05

**Result: `REGISTERED`.** All three conditions that `specs/trend-setup/PREREG_TREND_STEPS_v1.md` sets for becoming a preregistration are met and recorded below. This record changes no rule, no number, no hash and no window. It supersedes only the status line of that document, which was written before the merge and still says DRAFT.

**خلاصه‌ی فارسی:** متن پیش‌ثبت هنوز «DRAFT» می‌گوید چون پیش از ادغام نوشته شده بود. سه شرطش (تأیید ارزیاب مستقل، تعیین تکلیف مالک، ادغام در main) الان هر سه ثبت شده است. این رکورد هیچ قاعده، عدد، hash یا پنجره‌ای را عوض نمی‌کند. وضعیت همچنان UNPROVEN است: ثبت شدن یعنی «قاعدهٔ آزمون پیش از دیدن نتیجه قفل شد»، نه اینکه استراتژی سود می‌دهد.

Written by the implementation lead (Claude), who is also the author of the code under review. Nothing in this record is self-certified: the reviewer's messages reached the author through the owner and were not stored in this repository before today; only their verdict lines are quoted. Read 2026-12-05 from GitHub (`main` = `51f731f1fda5f4178268f679d62c685b0ed8502f`).

## 1. The question

`PREREG_TREND_STEPS_v1.md` (status line) says it becomes a preregistration only when (a) the independent reviewer has approved a version, (b) the owner has settled the open items in its section 9, and (c) that version is merged to `main`; E0 is the exact UTC instant of that merge. E0 is now in `main` while the text still says `DRAFT`. The external planning document supplied by the owner on 2026-12-05 (author not stated; treated as a proposal and checked item by item, see `2026-12-05-lab-status-snapshot.md`) asks for this contradiction to be resolved before any official evaluation.

## 2. Condition (c): merged

| Fact | Source read on 2026-12-05 | Value |
|---|---|---|
| PR #45 merged | GitHub `pulls/45` | `merged_at` = `2026-12-04T11:03:16Z`, by the owner |
| Merge commit | GitHub | `dd10a657be9207ca32195a168310fed273577a10`, parents `425eba31…` (main before) and `0a1b7b00537e60e970553757bd8028f762bbaefa` |
| The merged version is the reviewed head | git parents | the second parent is exactly the head the reviewer approved (see (a)) |
| Nothing else changed since | `git diff 0a1b7b0 51f731f` | only `specs/trend-setup/E0.txt` (new) and the generated `docs/FILE_INVENTORY_SHA256.csv` (one row); no code, spec, workflow or script differs |
| E0 file | PR #47, merged `2026-12-04T22:04:18Z` (merge commit `51f731f`) | `E0=2026-12-04T11:03:16Z`, `STEP2_END_12M=2027-12-04T00:00:00Z`, `STEP2_END_24M=2028-12-04T00:00:00Z`, `STEP3_END=2029-12-04T00:00:00Z` |
| CI on the merge commits | Actions | v1 synthetic verification run 47321648718, verify-source-artifacts run 47321648786, v0 synthetic run 47321648895 on `dd10a65`; verify-source-artifacts run 47434663328 and v0 synthetic run 47434663193 on `51f731f`. Software checks only, not research evidence. |

## 3. Condition (a): independent reviewer's approval

The reviewer is GPT, acting as the independent red-team auditor (it does not write the code). Drafts of this preregistration and its code, from the date line of the preregistration (each draft answers the review before it): second 2026-11-30, third 2026-12-01, fourth 2026-12-02, fifth 2026-12-02, sixth 2026-12-03, seventh and eighth 2026-12-04. Every review before the last returned findings (`NEEDS CHANGES`) that were fixed in the next draft; the last three were the repository identity of an official run (P1) and the public report formatter (P2, twice).

Final review of the eighth draft (relayed by the owner, 2026-12-04 14:23 Tehran). Quoted verdict lines:

> APPROVE — no blocking findings
> I approve this exact head for the owner to merge: `0a1b7b00537e60e970553757bd8028f762bbaefa`

Scope the reviewer stated: the evaluator and its tests (same Git blob at the code commit and at the head), the public/internal formatter split, the preregistration sections it was asked about, the three code hashes (v0 `e5e17e3d…`, v1 `c2289ef1…`, evaluator `d2a024f0…`), `D_MIN.txt` = `D_MIN_REGISTERED` = `0.30`, a static read of `SETUP_TREND_v1.md`, the CI logs (evaluator 70, v1 53, strategy tester v2 41, v0 20 tests) and the past-window rehearsal `47250479311` as plumbing only. Stated limits: the mutation counts (61 evaluator, 28 v1) are author-reported and were not independently re-run; the end-to-end test uses a fake loader; Python cannot enforce a private function; the approval is static and does not establish an edge.

Two non-blocking notes of that review were deliberately not applied, because any new commit would have voided the approval and changed the pinned evaluator hash: (1) a multi-line rehearsal label could carry the words `official run: True` while the real status field stays `False`; (2) the exact wording should say that `main()` is the only production path that calls the internal formatter with `official=True`. Both remain valid reading notes for anyone using a report.

E0 review (relayed by the owner, 2026-12-05 01:45 Tehran), quoted verdict lines:

> PASS — all four timestamps match
> APPROVE — E0 registration is correct. No timestamp correction is needed. D_min remains 0.30.

The reviewer compared line 1 of `E0.txt` with the GitHub `merged_at` of PR #45, checked the three ends against the month rule of section 2, and confirmed that PR #47's file and `main` have the same blob and that `D_MIN.txt` on `main` says `D_MIN=0.30`. It stated that it did not review the optional D_min analysis branch (see section 6).

## 4. Condition (b): the open items of section 9

| # | Item (as written in section 9) | State on 2026-12-05 | Evidence |
|---|---|---|---|
| 1 | D_min | Settled: 0.30, owner policy | `D_MIN.txt` and `D_MIN_REGISTERED=0.30`; the owner delegated the choice on 2026-12-03 and merged the PR that carries it; the reviewer accepted it as a policy threshold (2026-12-02) and checked on 2026-12-05 that it is unchanged at E0. A descriptive analysis (section 6) found no better value. It cannot be changed after E0. |
| 2 | Reviewer's approval of this text and of `SETUP_TREND_v1.md` | Done | section 3 |
| 3 | Evaluation script, "eighth draft, awaiting the reviewer" | Done: approved at head `0a1b7b0`. The sentence in the text is stale. | section 3 |
| 4 | Daily-bar close time | Settled: accepted by the reviewer on 2026-12-02 | the text of item 4 |
| 5 | E0 file and `D_MIN.txt` | Done | section 2; reviewer PASS on 2026-12-05 |
| 6 | Delisting and unpriced days: strict INCONCLUSIVE, "the owner to confirm" | **Settled by the owner on 2026-12-05** (below) | owner decision |
| 7 | Whether 100% coverage is attainable | Informational, not a decision. Unknown by construction (survivor universe). | the text of item 7 |

Section 8 (live use of policy A needs the owner's written acceptance of the risk) is not a registration condition; it applies before any real-money use of v1 sizing and is still open for that purpose.

**Owner decision on item 6, 2026-12-05** (the owner's wording, translated from Persian and shortened by the author): strict rule kept. A held position without a valid open price makes that day UNPRICED; no return is built from zero, a previous price, interpolation or an estimate; no invalid day is removed to make a result look better; no weight or denominator is changed after the fact; if any required calendar day has no valid return the whole window is INCONCLUSIVE; the cause of every uncounted day, its data source and its asset must be identified in the final report. In short: strict 100% coverage, no imputation, no silent dropping, INCONCLUSIVE on any required unpriced day. The owner also stated: never lower the coverage criterion because 100% is hard to reach, and the aim is a valid result, not necessarily PASS or FAIL.

### Gap against the owner's last requirement (open, not hidden)

The frozen evaluator (`evaluate_trend_steps.py`, hash in section 10 of the preregistration) reports the uncounted days as counts by cause (thin, unpriced for the rule, unpriced for comparator 1, comparator 2 without a return) and a per-coin data table (bars, missing days, early-close bars dropped, data digest). It does **not** list each uncounted day with its asset. A listing can be recomputed from the same public data, but the evaluator cannot be changed after E0 without a new version. Recommended, not yet done (register entry `D-TREND-REPORT-1` in `ROADMAP.md`): a separate, clearly labelled diagnostic that lists every uncounted day, asset and cause, reviewed before the first official evaluation date (2027-12-04), outside the verdict path, with no effect on the verdict.

### Note for future versions (owner, 2026-12-05)

An independent Data Recovery Policy could use alternative sources to fill missing data. If it is ever built, the alternative source, the selection rules and the price- and time-discrepancy controls must be written into a preregistration before the E0 of that version. It must not be added to Trend Setup v1 and must not change the current windows.

## 5. Stale text in the registered document (left as written)

The registered text is not edited after E0 (its section 5: no change after E0). These sentences were true when written and are superseded by this record: the status line (`DRAFT`); section 7 ("this eighth draft is not yet reviewed"); section 9 item 3 ("awaiting the reviewer"); section 9 items 1 and 5 ("the owner can still change it before the merge" — the merge has happened, so D_min is fixed); section 9 item 6 ("the owner to confirm" — done above). No rule, number, hash or window is affected.

## 6. D_min analysis (research only, after E0)

At the owner's request a descriptive analysis of the Step 2 benchmark drawdown was run on public data (`2026-12-05-trend-dmin-analysis.md`). Its filters were written before the first run and the rule's own historical results were not an input. It found that the benchmark's drawdown was at least 0.30 in every historical 12-month window and at least 0.43 in every 24-month window, so 0.30 would never have stopped a decision; it found no better value (the pre-declared tie-breaker gave 0.35, practically identical); and that an exposure-matched no-skill strategy passes the Step 2 ratio test at every D, which makes Step 2 a risk-control check, not evidence of skill. D_min stays 0.30. Same author, not independently reviewed.

## 7. What this record does not claim

- It does not claim that Trend Setup v1 has an edge. Status: UNPROVEN. An official verdict can only come from the manual workflow `run-trend-eval.yml` on `main`, after a window has closed (earliest: Step 2 at 2027-12-04).
- It does not change E0, `D_MIN.txt`, the 26-coin universe, the cost of 0.08% per side, policy A, the data hash, the strategy code, the coverage rule or the bootstrap.
- It does not make the paper record a KCEX or Nobitex record: costs are fixed assumptions on Binance daily data; the live record does not exist (no capital).
- Peeking rule: any descriptive snapshot of the forward track is labelled, produces no verdict and must not be used to stop, change or re-run anything (section 5 of the preregistration).
