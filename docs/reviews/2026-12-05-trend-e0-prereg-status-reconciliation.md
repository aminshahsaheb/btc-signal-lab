# Trend Setup v1: E0 and preregistration status — 2026-12-05

**Result: `REGISTRATION_STATUS = UNRESOLVED` and `OFFICIAL_EVALUATION = NOT_AUTHORIZED` until an independent reviewer decides the question in section 1.** This is a temporary, conservative label, not a verdict. This record changes no rule, no number, no hash and no window, and it does not choose between the possible outcomes (section 6).

**Correction note.** The first version of this record (pull request #48, commit `4b044a9`) said `REGISTERED`. That was too strong. It showed that all three registration conditions are met *today*; it did not show that condition (b) was met *at E0*, and its own table dated the owner's decision on item 6 after E0. The wording is withdrawn. The facts below were already in that version; what changes is the conclusion drawn from them.

**خلاصه‌ی فارسی:** سه شرط ثبت (تأیید ارزیاب مستقل، تعیین تکلیف مالک، ادغام در main) امروز هر سه برقرار است، ولی تأیید صریح مالک دربارهٔ بند ۶ حدود ۱۱ ساعت و ۳۸ دقیقه بعد از E0 داده شده، و متن پیش‌ثبت خودش بند ۶ را «the owner to confirm» نوشته بود. این‌که شرط (ب) در لحظهٔ E0 برقرار بود یا نه، سؤالی است که نویسندهٔ کد پاسخ نمی‌دهد؛ ارزیاب مستقل باید از روی همین رکورد تصمیم بگیرد. تا آن موقع: وضعیت ثبت = UNRESOLVED، اجرای رسمی = مجاز نیست (و پیش از 2027-12-05 هم عملاً ممکن نیست). E0، D_MIN، کد و پنجره‌ها دست‌نخورده‌اند. وضعیت همچنان UNPROVEN است.

Written by the implementation lead (Claude), who is also the author of the code under review and of the pre-merge instructions quoted in section 4. Nothing here is self-certified. The reviewer's messages reached the author through the owner and were not stored in this repository before today; only their verdict lines are quoted. Times marked *(session)* come from the author's session record, not from GitHub. Read 2026-12-05 from GitHub (`main` = `51f731f1fda5f4178268f679d62c685b0ed8502f`).

## 1. The question

`specs/trend-setup/PREREG_TREND_STEPS_v1.md` (status line, as merged) says: "Status: **DRAFT.** It becomes a preregistration only when (a) the independent reviewer (GPT) has approved a version, (b) the owner has settled the open items in section 9, and (c) that version is merged to `main`. **E0 = the exact UTC instant of that merge**".

Section 9 item 6, as merged, says: "**Delisting and unpriced days: strict INCONCLUSIVE, accepted by the reviewer on 2026-12-02; the owner to confirm.**"

E0 is `2026-12-04T11:03:16Z`. The question for the independent reviewer is exactly this: **was section 9 item 6 already settled before E0, or was the owner's explicit decision (after E0) necessary to complete condition (b)?** Two planning documents supplied by the owner on 2026-12-05 (authors not stated; treated as proposals, checked in `2026-12-05-current-state-audit.md`) ask for the contradiction between the registered E0 and the DRAFT text to be resolved; the second one asks this question in these words.

## 2. Condition (c): merged

| Fact | Source read on 2026-12-05 | Value |
|---|---|---|
| PR #45 merged | GitHub `pulls/45` | `merged_at` = `2026-12-04T11:03:16Z`, by the owner |
| Merge commit | GitHub | `dd10a657be9207ca32195a168310fed273577a10`, parents `425eba31…` (main before) and `0a1b7b00537e60e970553757bd8028f762bbaefa` |
| The merged version is the reviewed head | git parents | the second parent is exactly the head the reviewer approved (see section 3) |
| Nothing else changed since | `git diff 0a1b7b0 51f731f` | only `specs/trend-setup/E0.txt` (new) and the generated `docs/FILE_INVENTORY_SHA256.csv` (one row); no code, spec, workflow or script differs |
| E0 file | PR #47, merged `2026-12-04T22:04:18Z` (merge commit `51f731f`) | `E0=2026-12-04T11:03:16Z`, `STEP2_END_12M=2027-12-04T00:00:00Z`, `STEP2_END_24M=2028-12-04T00:00:00Z`, `STEP3_END=2029-12-04T00:00:00Z` |
| CI on the merge commits | Actions | v1 synthetic verification run 47321648718, verify-source-artifacts run 47321648786, v0 synthetic run 47321648895 on `dd10a65`; verify-source-artifacts run 47434663328 and v0 synthetic run 47434663193 on `51f731f`. Software checks only, not research evidence. |

PR #45 carries no GitHub review (reviews: 0); its comments are status posts written by the lab lead under the owner's account, and none of them addresses the registration conditions. The merge itself is the owner's act.

## 3. Condition (a): independent reviewer's approval

The reviewer is GPT, acting as the independent red-team auditor (it does not write the code). Drafts of this preregistration and its code, from the date line of the preregistration (each draft answers the review before it): second 2026-11-30, third 2026-12-01, fourth 2026-12-02, fifth 2026-12-02, sixth 2026-12-03, seventh and eighth 2026-12-04. Every review before the last returned findings (`NEEDS CHANGES`) that were fixed in the next draft; the last three were the repository identity of an official run (P1) and the public report formatter (P2, twice).

Final review of the eighth draft (relayed by the owner at 2026-12-04 14:23 Tehran = `10:53Z` *(session)*, about ten minutes before E0). Quoted verdict lines:

> APPROVE — no blocking findings
> I approve this exact head for the owner to merge: `0a1b7b00537e60e970553757bd8028f762bbaefa`

Scope the reviewer stated: the evaluator and its tests (same Git blob at the code commit and at the head), the public/internal formatter split, the preregistration sections it was asked about, the three code hashes (v0 `e5e17e3d…`, v1 `c2289ef1…`, evaluator `d2a024f0…`), `D_MIN.txt` = `D_MIN_REGISTERED` = `0.30`, a static read of `SETUP_TREND_v1.md`, the CI logs (evaluator 70, v1 53, strategy tester v2 41, v0 20 tests) and the past-window rehearsal `47250479311` as plumbing only. Stated limits: the mutation counts (61 evaluator, 28 v1) are author-reported and were not independently re-run; the end-to-end test uses a fake loader; Python cannot enforce a private function; the approval is static and does not establish an edge. The reviewer's approval is of the head and its code; the quoted lines do not say anything about section 9 item 6 or about the owner's confirmation.

Two non-blocking notes of that review were deliberately not applied, because any new commit would have voided the approval and changed the pinned evaluator hash: (1) a multi-line rehearsal label could carry the words `official run: True` while the real status field stays `False`; (2) the exact wording should say that `main()` is the only production path that calls the internal formatter with `official=True`. Both remain valid reading notes for anyone using a report.

E0 review (relayed by the owner, 2026-12-05 01:45 Tehran = `22:15Z` *(session)*), quoted verdict lines:

> PASS — all four timestamps match
> APPROVE — E0 registration is correct. No timestamp correction is needed. D_min remains 0.30.

The reviewer compared line 1 of `E0.txt` with the GitHub `merged_at` of PR #45, checked the three ends against the month rule of section 2, and confirmed that PR #47's file and `main` have the same blob and that `D_MIN.txt` on `main` says `D_MIN=0.30`. It stated that it did not review the optional D_min analysis branch (section 7). That review is about the *timestamps*; it did not address condition (b).

## 4. Condition (b): the open items of section 9, and the chronology

### 4.1 The items

| # | Item (as written in section 9) | State at E0 | State on 2026-12-05 |
|---|---|---|---|
| 1 | D_min | Written as 0.30 in the text and in `D_MIN.txt`; text says the owner "can still change it in this pull request before the merge". The owner delegated the choice to the author on 2026-12-03 *(session)*. Before the merge the author told the owner that 0.30 stays unless he objects *(session)*. The owner merged without objecting. | Unchanged. Fixed after E0. |
| 2 | Reviewer's approval of the text and of `SETUP_TREND_v1.md` | Given at `10:53Z` (section 3) | Done |
| 3 | Evaluation script, "eighth draft, awaiting the reviewer" | Approved at head `0a1b7b0` before the merge; the sentence in the text is stale | Done |
| 4 | Daily-bar close time | Accepted by the reviewer on 2026-12-02 (text of item 4) | Done |
| 5 | E0 file and `D_MIN.txt` | By construction after the merge | Done (PR #47; reviewer PASS `22:15Z`) |
| 6 | Delisting and unpriced days: strict INCONCLUSIVE, "accepted by the reviewer on 2026-12-02; **the owner to confirm**" | **No explicit owner statement on this item before E0 that the author can show** (section 4.2) | **Explicit owner decision at `2026-12-04T22:41Z`** (below) |
| 7 | Whether 100% coverage is attainable | Informational, not a decision; unknown by construction (survivor universe) | Same |

Section 8 (live use of policy A needs the owner's written acceptance of the risk) is not a registration condition; it applies before any real-money use of v1 sizing and is still open for that purpose.

### 4.2 Timeline

| UTC | Tehran | Event | Source |
|---|---|---|---|
| 2026-12-02 | | Reviewer accepts the strict rule for unpriced days (as written in item 6) | text of item 6 |
| 2026-12-02 `23:28Z` | 2026-12-03 02:58 | Owner to the author, about the reviewer's reply: "do whatever is necessary yourself, you have permission" (a general delegation; it does not name item 6) | *(session)* |
| 2026-12-04 `10:53Z` | 14:23 | Reviewer's approval of head `0a1b7b0` relayed | *(session)*, section 3 |
| 2026-12-04 `10:59Z` | 14:29 | The author's step-by-step instruction before the merge: merge PR #45; "one confirmation from you" is **D_min = 0.30** (object before the merge or it stays). **Item 6 is not mentioned.** | *(session)* |
| 2026-12-04 `11:03:16Z` | 14:33:16 | PR #45 merged by the owner = **E0** | GitHub |
| 2026-12-04 `22:04:18Z` | 2026-12-05 01:34 | PR #47 (E0 file) merged | GitHub |
| 2026-12-04 `22:15Z` | 2026-12-05 01:45 | Reviewer's E0 check relayed: PASS | *(session)* |
| 2026-12-04 `22:41:54Z` | 2026-12-05 02:11 | **Owner's explicit decision on item 6**, answering the author's question, which said the reviewer had accepted the strict rule and that only the owner's confirmation remained | *(session)* |

The explicit decision came about **11 hours 38 minutes after E0**. The author's own register entry `D-TREND-1` (in the pull request that carries this record) describes the item as "Owner confirmation was pending".

**Owner's decision on item 6** (the owner's wording, translated from Persian and shortened by the author): strict rule kept. A held position without a valid open price makes that day UNPRICED; no return is built from zero, a previous price, interpolation or an estimate; no invalid day is removed to make a result look better; no weight or denominator is changed after the fact; if any required calendar day has no valid return the whole window is INCONCLUSIVE; the cause of every uncounted day, its data source and its asset must be identified in the final report. In short: strict 100% coverage, no imputation, no silent dropping, INCONCLUSIVE on any required unpriced day. The owner also stated: never lower the coverage criterion because 100% is hard to reach, and the aim is a valid result, not necessarily PASS or FAIL.

### 4.3 What each reading rests on (not a decision)

**"Settled before E0"** would rest on: the strict rule is written in the merged text; the reviewer had accepted it; the owner merged the exact text that contains it, with a general delegation in place; the decision of `22:41Z` repeats the rule and changes none of its terms.

**"Not settled before E0"** would rest on: the merged text itself lists the item as "the owner to confirm"; the author's pre-merge instruction asked the owner about D_min only; the owner's explicit decision is dated after E0, by 11 h 38 min; the decision also asks for more in the final report (source and asset of every uncounted day) than the frozen text or evaluator provides (section 4.4), so it is not a word-for-word confirmation of the registered text; and the condition is written as "has settled", not "settles by merging".

The author does not decide this. The independent reviewer must, from the repository history and the wording above.

### 4.4 Gap against the owner's last requirement (open, not hidden)

The frozen evaluator (`evaluate_trend_steps.py`, hash in section 10 of the preregistration) reports the uncounted days as counts by cause (thin, unpriced for the rule, unpriced for comparator 1, comparator 2 without a return) and a per-coin data table (bars, missing days, early-close bars dropped, data digest). It does **not** list each uncounted day with its asset. A listing can be recomputed from the same public data, but the evaluator cannot be changed after E0 without a new version. Register entry `D-TREND-REPORT-1` in `ROADMAP.md`: a separate, clearly labelled diagnostic that lists every uncounted day, asset and cause, reviewed before the first possible official evaluation (2027-12-05), outside the verdict path, with no effect on the verdict.

### 4.5 Note for future versions (owner, 2026-12-05)

An independent Data Recovery Policy could use alternative sources to fill missing data. If it is ever built, the alternative source, the selection rules and the price- and time-discrepancy controls must be written into a preregistration before the E0 of that version. It must not be added to Trend Setup v1 and must not change the current windows.

## 5. Stale text in the registered document (left as written)

The registered text is not edited after E0 (its section 5: no change after E0). These sentences were true when written and are not the current state: the status line (`DRAFT`); section 7 ("this eighth draft is not yet reviewed"); section 9 item 3 ("awaiting the reviewer"); section 9 items 1 and 5 ("the owner can still change it before the merge": the merge has happened, so D_min is fixed); section 9 item 6 ("the owner to confirm": see section 4). Whether this record may *supersede* the status line is part of the question in section 6, not something this record asserts.

## 6. Possible outcomes (for the independent reviewer; the author does not choose)

- **A.** The reviewer finds that all conditions were already satisfied before E0. Then the reasoning is recorded, independent approval is requested for that record, every frozen file stays unchanged, and the work continues under the registered protocol.
- **B.** The reviewer finds that a condition was incomplete at E0. Then the registered version is preserved and its history is not rewritten; a new preregistration version is prepared with every rule and code hash recorded; a new E0 is set only after the conditions are met; the owner approves before any merge.

Facts the reviewer may want for B, without a recommendation: the code, universe, cost, windows rule and evaluator are not at issue in this question; a new E0 moves the three window ends by the number of days between the two E0s; the paper record can be recomputed from public data for any E0; the evaluator reads `E0.txt` and checks hashes of code, so the consequences for the pinned hashes and the official workflow need a reviewer's check before anything is touched.

Until a decision: `REGISTRATION_STATUS = UNRESOLVED`, `OFFICIAL_EVALUATION = NOT_AUTHORIZED`. This costs nothing now: the frozen evaluator refuses to evaluate before the day after a window's end has closed (earliest official Step 2 run `2027-12-05T00:00:00Z`; static read of lines 441 to 443, see the audit).

## 7. D_min analysis (research only, after E0)

At the owner's request a descriptive analysis of the Step 2 benchmark drawdown was run on public data (`2026-12-05-trend-dmin-analysis.md`). Its filters were written before the first run and the rule's own historical results were not an input. It found that the benchmark's drawdown was at least 0.30 in every historical 12-month window and at least 0.43 in every 24-month window, so 0.30 would never have stopped a decision; it found no better value (the pre-declared tie-breaker gave 0.35, practically identical); and that an exposure-matched no-skill strategy passes the Step 2 ratio test at every D, which makes Step 2 a risk-control check, not evidence of skill. D_min stays 0.30. Same author, not independently reviewed.

## 8. What this record does not claim

- It does not claim that Trend Setup v1 has an edge. Status: UNPROVEN.
- It does not claim that the preregistration was valid at E0, and it does not claim that it was not (section 6).
- It does not authorise an official evaluation. Only the manual workflow `run-trend-eval.yml` on `main` can produce one, after a window has closed and after the question above is decided.
- It does not change E0, `D_MIN.txt`, the 26-coin universe, the cost of 0.08% per side, policy A, the data hash, the strategy code, the coverage rule or the bootstrap.
- It does not make the paper record a KCEX or Nobitex record: costs are fixed assumptions on Binance daily data; the live record does not exist (no capital).
- Peeking rule: any descriptive snapshot of the forward track is labelled, produces no verdict and must not be used to stop, change or re-run anything (section 5 of the preregistration).
