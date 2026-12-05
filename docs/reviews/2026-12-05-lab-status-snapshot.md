# Lab status snapshot — 2026-12-05

A dated snapshot (a RECORD: accurate for its date, never edited except to add a correction note). Living documents do not copy these SHAs and counts; they point here. It is a process record, not research evidence: nothing here shows a trading edge.

Read from GitHub on 2026-12-05 at about 17:10 Tehran (13:40 UTC) through the REST API and a fresh `git fetch` (GraphQL is not available from this session). Written by the implementation lead (Claude), who is the author of most of the code listed; nothing is self-certified.

## 1. Repository state

| Item | Value |
|---|---|
| `main` | `51f731f1fda5f4178268f679d62c685b0ed8502f` (merge of PR #47, committed 2026-12-05 01:34 +03:30) |
| Branch protection | GitHub reports `protected: true`. The ruleset details (required approvals, required checks) were **not** re-read in this pass; the last reading is in `STATUS.md` (2026-11-07) and `ROADMAP.md` D-RULESET-1. |
| Git tree | 440 tree entries = 351 file blobs + 89 directory entries; response not truncated |
| Open PRs | one: #46 (Zero-Pip Lab v2), Draft, head `5b04759fb9d785c4496d8c3de2fd1b7fc9e7cd8a` |
| PR #45 | merged 2026-12-04T11:03:16Z, merge commit `dd10a657be9207ca32195a168310fed273577a10` (second parent `0a1b7b00537e60e970553757bd8028f762bbaefa`) |
| PR #47 | merged 2026-12-04T22:04:18Z (E0 file), merge commit `51f731f…` |
| Remote branches | 44 including `main`. Four concern Trend and Zero-Pip: `research/trend-setup-2026-11-20` (PR #45, merged), `research/trend-setup-e0` (PR #47, merged), `research/trend-setup-dmin-analysis` (not merged; its script is added to `main` by the pull request that carries this record), `research/zero-pip-2026-11-24` (PR #46, open). Deleting branches is not possible from this session (the proxy refuses it); the owner's cleanup script and the GitHub Branches page do it. |
| Actions on `main` | `51f731f`: verify-source-artifacts 47434663328 success, Trend Setup v0 synthetic verification 47434663193 success. `dd10a65`: Trend Setup v1 synthetic verification 47321648718 success (also verify-source-artifacts 47321648786, v0 synthetic 47321648895). These are file-integrity and synthetic checks, not performance evidence. |
| Trend registration files | `specs/trend-setup/E0.txt` (E0 = `2026-12-04T11:03:16Z`; ends 2027-12-04, 2028-12-04, 2029-12-04, 00:00:00Z, exclusive) and `specs/trend-setup/D_MIN.txt` (`D_MIN=0.30`) |
| Frozen code hashes | v0 `e5e17e3de5d8ed36b33712726cfe81256a0ee7ec8ad66cf87f2885fd3fc2bc6f`; v1 `c2289ef185cd2d75b09b43d3e7b239cb244e1f2b92cdfa23379c731740e9b9dd`; evaluator `d2a024f072eee94e90a1ed1c4e2ef646841b8a5a7a34b518186863dbeea755e0` |

## 2. The external planning document, checked item by item

The owner supplied a planning document dated 2026-12-05 (author not stated). It is treated as a proposal. Its factual claims about the repository were checked:

| Claim | Result |
|---|---|
| `main` is `51f731f…` and protected | Confirmed (`protected: true`; ruleset not re-read) |
| Tree count 440 | Confirmed as entries; 351 of them are files, 89 are directories (the document does not say so) |
| Only open PR is #46, Draft | Confirmed |
| PR #45 and #47 merge times and SHAs | Confirmed |
| Actions runs listed | Confirmed |
| `STATUS.md` and `ROADMAP.md` still dated 2026-11-07 and silent on Setup Lab, Search Lab, Trend, Zero-Pip | Confirmed (neither file contained the word Trend before this pull request) |
| The README header warns that Setup/Search/Trend statuses are older | **Not confirmed**: the README header does not mention them; the README mentioned Trend only in its layout tree |
| Setup Lab v1: one run, no setup passed (S1 INCONCLUSIVE, S2 FAIL, S3 FAIL, S4 INCONCLUSIVE, S5 INCONCLUSIVE) | Confirmed from `RESULTS_SETUPLAB_v1.md` (run 44456059772) |
| Search Lab v1: four candidates, all INCONCLUSIVE, no candidate | Confirmed from `RESULTS_SEARCHLAB_v1.md` (run 44700213346) |
| Zero-Pip v2 is in PR #46 only: NO_CANDIDATE, six rules FAIL, code hash `09b23b4d…1288dd`, run 45801961153 | Confirmed from `RESULTS_ZEROPIP_v2.md` in the PR head. The PR description still describes v1 ("no real-data output exists yet"); read the result files, not the description. |
| Short-side family `NOT_SUPPORTED`; long-history result descriptive | Confirmed from `RESULTS_SHORTSIDE_v1.md` (run 44994463505) and `RESULTS_LONGHISTORY_v1.md` (run 44965222548) |
| Trend v1 prereg text still says DRAFT although E0 exists | Confirmed; resolved by `2026-12-05-trend-e0-prereg-status-reconciliation.md` |
| The prereg names KCEX, not Nobitex, as the live venue; paper costs are a fixed 0.08% per side on Binance data | Confirmed. The owner's current target venue is an open decision (`D-VENUE-1`). |

Two of its proposed deliverables were adapted to the repository's own rules (`INDEX.md`): the dated snapshot lives in this record, not in a new `STATUS_2026-12-05.md`; and open decisions are added to the existing register in `ROADMAP.md` instead of a second `OPEN_DECISIONS.md`, because `INDEX.md` requires one place for current state and one register.

## 3. What was not done in this pass

- No official evaluation was run (none is possible before 2027-12-04) and no rehearsal.
- PR #46 was not reviewed and not merged; D-LIQ, Forward Journal r7, Move-Odds and Risk-First were not touched.
- No venue-economics work was started (venue not decided). No credential, order or account data was used.
- The ruleset, repository visibility and secrets screening were not re-audited.
