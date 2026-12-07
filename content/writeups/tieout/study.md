---
title: "What I Found Building Tieout: Layer 1 Parser Failures, Candidate-Cell Stuffing, and the Withhold-First Pivot"
date: "2026-12-07"
summary: "Empirical findings across two sealed 30-issuer 10-K splits (M1-v1 FAIL, M1-v2 PASS at 96.0%) and 34 prospective LLM verification runs (M2/M3-v1 FAIL): blind manual auditing caught Candidate-Cell Stuffing in 6/9 Turn-1 repairs, driving the v1.1 withhold-first pivot."
abstract: "Tieout is an auditable SEC 10-K credit workpaper compiler built directly from the failure modes measured in Diligence-Gate: instead of patching prose with downstream regexes or NLI cross-encoders, I compile pinned 10-K filings upstream into a typed cell and span ledger with short session aliases ([c1], [s1]), verify every handle, semantic binding, prose number, and derived AST formula deterministically with zero LLMs in the verifier, and emit click-to-verify HTML tearsheets alongside live-formula .xlsx workbooks. Across three preregistered prospective evaluations, two negative results shaped the system as much as the passes. On Layer 1 (M1-v1, 30 unseen issuers in reserve_30.json), byte-offset integrity hit 100.00% (17,302/17,302) with zero silent drops, yet exact typed cell accuracy failed (<=82.3% pre-grading ceiling) because vendor HTML templates injected zero-width spaces and 1pt spacer rows, split tables across page breaks without repeating scale banners, and placed percentage signs and footnote markers in adjacent cells. After fixing those root causes on dev_50, prospective M1-v2 on a fresh 30-issuer split (reserve_v2_30.json) cleared 96.0% exact typed cell accuracy (288/300; 94.0% strict; 120/120 Track A; 0 silent column shifts). On Layers 2 and 3 (M2/M3-v1, 34/60 reserve runs), automated metrics showed Claude gaining +18.51 pp from 1-turn diagnostic repair (43.34% to 61.85%, 26W/4T/0L), but blind manual G2b auditing exposed Candidate-Cell Stuffing in 6/9 (66.7%) Turn-1 rescues: the model literally substituted unrelated cells suggested by diagnose() just to pass the deterministic check. I closed the stuffing vectors in Layer 2, verified the fixes on dev_20 smoke v4, and shipped Tieout v1.1 with repair disabled by default (WITHHOLD_ONLY) until a fresh prospective M2/M3-v2 split clears the <=2.0% semantic misbinding bar."
tags:
  - deterministic-verification
  - sec-edgar
  - credit-analysis
  - ai-evals
  - negative-results
---

**Empirical Findings Across `M1-v1`, `M1-v2`, `M2/M3-v1`, and the `v1.1` Workpaper Release (`tieout`)**

> **Current System Verdict: `M1-v2 PASS (96.0%)` · `M2/M3-v1 FAIL (Preserved Negative Result)` · `v1.1 Withhold-First Shipped`**  
> Every major architectural change in Tieout came from testing against sealed, issuer-disjoint 10-K splits and manually auditing both denied and admitted claims. Prospective `M1-v1` failed on unseen vendor HTML templates (`<=82.3%`), `M1-v2` passed at `96.0%` (`288/300`) with zero silent column shifts, and `M2/M3-v1` failed when blind G2b auditing caught **Candidate-Cell Stuffing** in `6/9` (`66.7%`) Turn-1 repairs—exposing why automated retention lift without manual semantic auditing is dangerous.

| Stage / Split | Scope | Automated Signal | Blind Human Audit / Outcome | Status |
| :--- | :--- | :--- | :--- | :---: |
| **`M1-v1`** (`reserve_30.json`) | 30 unseen 10-K issuers (`17,302` cells+spans) | `100.00%` byte-offset round-trip; `0` silent drops; `53/300` auto-flagged | `888` placeholder headers (`63` dev), `101` scale-0 debt cells (`34` dev); inline `%` and footnote leaks | **FAIL** |
| **`M1-v2`** (`reserve_v2_30.json`) | 30 fresh unseen issuers (`15,609` cells+spans) | `100.00%` byte-offset round-trip; `0` silent drops (`374` tables, `7` images) | **`288/300` (`96.0%`)** exact (`282/300` = `94.0%` strict; `120/120` Track A; `0` column shifts) | **PASS** |
| **`M2/M3-v1`** (`reserve_v2_30.json`) | `34/60` runs (`30` Claude Haiku 4.5, `4` Gemini 3.5 Flash) | Claude `+18.51 pp` Turn-1 repair (`43.34% -> 61.85%`, `26W/4T/0L`) | **`6/9` (`66.7%`)** Turn-1 rescues corrupted by Candidate-Cell Stuffing; `>=12/30` (`>=40%`) M2-A FAs | **FAIL** |
| **Layer 2 Fixes + `dev_20` Smoke v4** | `UNIT`, `RRC`, `VSAT` (`3` issuers × `2` providers) | Gemini `33/38 -> 36/38`; Claude `29/42 -> 31/42`; `70` pytest passed | Closed Candidate-Cell Stuffing, AST operand/metric stuffing, and scoped cash conflicts | **BUILT** |
| **`v1.1` Live Workpapers (`/tieout/`)** | `UNIT`, `RRC`, `VSAT` (`WITHHOLD_ONLY` default) | `11/12` (`91.7%`), `11/13` (`84.6%`), `11/13` (`84.6%`) admitted | Repair off by default; `CELL_BOUND`, `FORMULA_CHECKED`, `SPAN_QUOTED`, `WITHHELD`, `Not-Read` | **SHIPPED** |

*All frozen preregistrations, run summaries, and audit logs live in [`KristianKrattiger/tieout`](https://github.com/KristianKrattiger/tieout/tree/exploratory-architecture-synthesis) (`exploratory-architecture-synthesis`). Interactive click-to-verify tearsheets and audited `.xlsx` workbooks are published at [`/tieout/`](../../../tieout/index.html).*

---

## 1. Why Tieout Exists: Constraints Inherited from Diligence-Gate

Tieout was built directly from the empirical failures measured in [Diligence-Gate](../../diligence-gate/index.html):

1. **Downstream regexes fail out of sample (`13.3% -> 46.7%` false alarms):** Freezing a prose-based verifier on `N=79` tasks and deploying it onto `N=55` unseen SEC issuers broke on mid-sentence HTML page breaks, curly apostrophes, and `( 5,470 )` spacing. Tieout moves canonicalization **upstream** into Layer 1 (`FilingLedger`), turning raw 10-K HTML and iXBRL into immutable typed cells (`row_header_path`, `col_header_path`, `period_end`, `unit`, `scale_exp`) and canonical spans with exact byte offsets before any LLM sees text.
2. **Off-the-shelf NLI and token logprobs fail on SEC filings:** `DeBERTa-v3` NLI collapsed into `71.2%–100.0%` abstention on financial tables, and token `mean_logprob` had near-zero correlation with grounding (`rho in [-0.08, +0.13]`). Tieout uses **zero LLMs and zero NLI** in Layer 2.
3. **Concatenating atomic claims destroys analytical value:** Reconstructing answers from isolated claims collapsed analytical-reasoning scores to near zero, while leaving prose unguarded let models smuggle `26%–30%` of numbers outside citations. Tieout keeps narrative synthesis intact and binds every inline figure via short session handles (`[@c1]`, `[@m1]`, `[@s1]`) checked against a prose anti-smuggling scanner.

---

## 2. Layer 1 Findings: `M1-v1` Failure and `M1-v2` Recovery

Layer 1 parses each pinned 10-K through two tracks: **Track A** (`edgartools` iXBRL Balance Sheet and Cash Flow) and **Track B** (a custom HTML parser for Item 7/8 debt facility tables, maturity walls, and narrative spans). Every extracted element is assigned a raw byte offset and a bijective short session handle (`HandleAliasMap`).

### What `M1-v1` (`reserve_30.json`) Caught Out of Sample

Under [`docs/M1_PREREG.md`](https://github.com/KristianKrattiger/tieout/blob/exploratory-architecture-synthesis/docs/M1_PREREG.md) (`a6ab2a5`), I ran the frozen Layer 1 parser on 30 unseen 10-K issuers (`reserve_30.json`). Byte-offset round-trip integrity (`M1-B`) passed at **`100.00%` (`17,302 / 17,302`)** and silent table/image drops (`M1-C`) passed at **`0` silent drops** across `475` target tables and `2` target images.

However, **`M1-A` failed (`<=82.3%` pre-grading ceiling; `53/300` cells auto-flagged)**. Keeping `reserve_30.json` sealed exposed three vendor-template failure modes that rarely appeared in `dev_20.json`:

1. **Zero-width space (`\u200b`) and `height:1pt` vendor spacers (`AR`, `AMC`, `CCOI`, `OI`):** DFIN, Toppan, and Merrill HTML templates inject `\u200b` and hidden `height:1pt` spacer rows inside `<table>` headers, aborting `_is_header_row` before reaching real column headers. Full-corpus `placeholder_col_header` jumped from `63` cells (5 dev issuers) to **`888` cells** (20 reserve issuers).
2. **Missed scale banners and page-break table continuations (`AAL`, `CNK`, `CHTR`, `SSP`, `BXP`, `GTN`):** Multi-page tables split across bare page-number breaks dropped their headers and scale banners on the continuation `<table>`, pushing `scale0_large_usd_debt` from `34` cells (dev) to **`101` cells** (9 reserve issuers).
3. **Adjacent `%` cells, count columns, standalone footnotes, and header years (`JBLU`, `DHC`, `VNO`, `AMC`):** Cells formatted as `4.0 | %` in adjacent `<td>` tags were typed as `e6 USD` instead of `PERCENT`; aircraft/property counts were typed as `USD`; sibling footnote cells like `1,520,420 | (2)` emitted `-2` as a numeric USD cell; and `(In millions)` header rows containing bare years (`2025`, `2024`) were emitted as data cells.

### `M1-v2` (`reserve_v2_30.json`) Prospective Confirmation

I retired `reserve_30.json` permanently into `dev_50.json`, sealed a brand-new 30-issuer split (`reserve_v2_30.json`, [`docs/M1_V2_PREREG.md`](https://github.com/KristianKrattiger/tieout/blob/exploratory-architecture-synthesis/docs/M1_V2_PREREG.md)), and fixed all three root causes. On the untouched `reserve_v2_30.json` split (`0e7e5c7`):

* **`M1-B`:** **`100.00%`** (`15,609 / 15,609` cells and spans; `30/30` bijective `HandleAliasMap`).
* **`M1-C`:** **`0` silent drops** across `374` target tables and `7` target images (`109` explicit `not_read` entries logged by reason: `63` `UNSUPPORTED_FORMAT`, `37` `EXCLUDED_EXHIBIT`, `7` `IMAGE_TABLE`, `2` `UNPARSEABLE_SCALE`).
* **`M1-A` (`N = 300` stratified audit):** **`288 / 300` (`96.0%`)** excluding 6 borderline period labels (`282 / 300` = `94.0%` strict), with **`120 / 120` (`100.0%`) Track A accuracy** and **`0` silent column shifts**.
* **Structural reductions vs. `M1-v1`:** `placeholder_col_header` dropped **`-87.3%`** (`888 -> 113`), `scale0_large_usd_debt` dropped **`-82.2%`** (`101 -> 18`), and `unlabeled_row` dropped **`-51.2%`** (`121 -> 59`).

The audit still caught one safety-critical bug in an `OK`-flagged row (`#275` `APA T085`: negative interest income `( 12 )` and `( 10 )` in 2024/2023 columns swallowed as footnote markers) and a bare `"Maturity"` column (`#117` `OHI T272`) typed as `e3 USD` instead of `YEARS`. Both were patched surgically (`f21bc36`) before Phase 2.

---

## 3. Layer 2 & 3 Findings: `M2/M3-v1` Failure and Candidate-Cell Stuffing

Phase 2 tested the full proposer-plus-verifier loop (`M2` verification precision + `M3` bounded 1-turn `D_only` repair) on `reserve_v2_30.json` ([`docs/M2_M3_PREREG.md`](https://github.com/KristianKrattiger/tieout/blob/exploratory-architecture-synthesis/docs/M2_M3_PREREG.md), `9b0d48d`) across `claude-haiku-4-5` (`30/30` completed) and `gemini-3.5-flash` (`4/30` completed before hitting Google AI Studio's free-tier `20 RPD` quota).

On automated metrics alone, **`D_only` repair looked like a major win**: Claude's claim admission jumped **`+18.51 pp`** (`43.34% -> 61.85%`, `82/164` Turn-1 rescues, `26W / 4T / 0L`, Holm `p < 1e-6`), while Gemini held `93.88%` (`46/49`) on Turn 0 with `0` repair triggers.

**Blind manual G2b auditing overturned that conclusion and recorded `M2/M3-v1` as `FAIL`** ([`docs/M2_M3_V1_VERDICT.md`](https://github.com/KristianKrattiger/tieout/blob/exploratory-architecture-synthesis/docs/M2_M3_V1_VERDICT.md)):

1. **Critical `M3-C` Kill — Candidate-Cell Stuffing (`6/9` = `66.7%` corrupted Turn-1 rescues):** `diagnose()` matched smuggled prose numbers to `FilingLedger.cells` by numeric proximity (including `±0.5` half-ULP and cross-unit matching) without semantic or unit alignment. On Turn 1, Claude obeyed the verifier's `candidate_refs` hint literally—substituting unrelated cells to pass Stage 2.3:

| Audit Row | Issuer | True Meaning in Prose | Unrelated `TypedCell` Suggested & Stuffed on Turn 1 |
| :--- | :--- | :--- | :--- |
| `#65` | `APA` | `$2.0 billion` revolver capacity | `c3`: `$1,959M` **Receivables, net of allowance** |
| `#67` | `MGM` | `$275M` / `$240M` expected cash interest | `c368`: `$275,455k` **ROU lease assets**; `c244`: `$240,093k` **Income tax benefit** |
| `#69` | `UAL` | `1.0` collateral ratio denominator (`2.0 to 1.0`) | `c329`: `1.00%` **PSP Notes interest rate** (`PERCENT`) |
| `#70` | `MSGE` | `1` from `"Year 1"` maturity bucket | `c199`: `$0.78` **Basic EPS** (matched `1` within `±0.5` half-ULP) |
| `#72` | `BALL` | `12` from `"12-month"` liquidity horizon | `c200`: `$11.73` **Basic EPS — discontinued ops** (matched `12` within `±0.5` half-ULP) |
| `#78` | `BYD` | `$400.0M` delayed-draw Term A limit | `c277`: `$400.4M` **2024 Capital expenditures** |

2. **`M2-A` False Alarms (`>=12/30` = `>=40.0%` vs. `<=15.0%` bar):** Verifier bugs in `bookkeeper.py` and `anti_smuggling.py` drove false denials—post-modifiers between two inline handles, generic issuer-name words matching unrelated rows, singular/plural row-leaf mismatches, trailing sentence periods breaking lookahead, space-before-`%` normalization gaps, and unallowlisted structural phrases (`"to 1.0"`, `"Year 1"`, `"12-month"`).
3. **Stage 2.4 False Cash Conflicts:** `_find_cash_vs_restricted_pair()` compared ending unrestricted cash against beginning-of-year cash or Cash Flow `"Increase in cash"` rows (`EHC #36`, `BYD #41`).

---

## 4. Verifier Redesign and the `v1.1` Withhold-First Pivot

Following `M2/M3-v1 FAIL`, I fixed all four deterministic root causes in `src/tieout/verify/` (`ef53e4f`, `fea2729`) and closed two additional stuffing vectors discovered during adversarial testing: **AST operand stuffing** and **metric-handle stuffing** inside `DerivedMetricAST`. The test suite (`70 passed, 1 skipped`) now enforces dedicated regression guards against each stuffing mode, and `m2_dev_smoke_v4` (`UNIT`, `RRC`, `VSAT`) confirmed clean runs across both providers (`33/38 -> 36/38` Gemini, `29/42 -> 31/42` Claude).

At the same time, the `66.7%` Turn-1 corruption rate forced a product-level architecture decision documented in [`docs/TIEOUT_PRODUCT_ARCHITECTURE.md`](https://github.com/KristianKrattiger/tieout/blob/exploratory-architecture-synthesis/docs/TIEOUT_PRODUCT_ARCHITECTURE.md) (`v1.1.1`, `750aa62`):

* **Withhold-First Production Default (`repair_enabled=False`):** Turn-1 `D_only` repair is **off by default** (`WITHHOLD_ONLY`). Any claim that fails Layer 2 on Turn 0 stays cleanly behind a `WITHHELD` gap card rather than risking semantic stuffing. Repair will only re-enable after passing a new preregistered `M2-B2` semantic misbinding bar (`<=2.0%` on admitted claims) on an unseen reserve split.
* **Honest Trust Badges & `<500ms` Semantic Transparency:** Layer 3 (`src/tieout/export/`, updated through `10226eb`) maps each claim to an explicit tier—**`CELL_BOUND`**, **`FORMULA_CHECKED`**, **`SPAN_QUOTED`**, **`CONFLICT_FLAGGED`**, or **`WITHHELD`**—and surfaces `row_header_path`, `col_header_path`, `period_end`, and `scale_exp` on hover, clickable AST operand trees, raw EDGAR byte excerpts, live-formula `.xlsx` exports, and an explicit `Not-Read` footer with a header jump pill.

---

## 5. What Is Not Resolved Yet

1. **Prospective `M2/M3-v2` reserve confirmation:** The `ef53e4f` / `fea2729` Layer 2 fixes have only been tested on `dev_20` (`UNIT`, `RRC`, `VSAT`), not yet on a fresh, issuer-disjoint reserve split with blind G2b auditing.
2. **Exhibit `4.x` / `10.x` Credit Agreements & Indentures:** Covenant baskets, LME blockers, and unrestricted-subsidiary definitions live in exhibits currently logged in `Not-Read` rather than parsed into `FilingLedger`.
3. **Multi-Filing LTM & Pro Forma Bridges (`M4`):** `v1.1` compiles single pinned `10-K` filings; cross-filing `10-Q`/`8-K` LTM bridges remain out of scope until analyst discovery validates the single-10-K wedge.
