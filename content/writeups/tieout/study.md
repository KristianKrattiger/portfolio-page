---
title: "What I Found Building Tieout: Layer 1 Parser Failures, Candidate-Cell Stuffing, and the Withhold-First Pivot"
date: "2026-12-07"
summary: "Empirical findings across two sealed 30-issuer 10-K splits (M1-v1 FAIL, M1-v2 PASS at 96.0%; M2/M3-v1 FAIL on 66.7% Candidate-Cell Stuffing; M2-B2 local Qwen4-35B-A3B FAIL on 2/10 sycophantic-compliance regressions and 10.0% semantic misbinding despite 87.81% retention and 0/10 stuffing), confirming the v1.1 withhold-first default."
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
| **Qwen 4 `dev_20` Calibration** | Local `Qwen4-35B-A3B` (`UD-IQ4_XS`), `20` dev issuers | `100.0%` (`40/40`) 3-issuer `low` sweep; `84.45%` (`239/283`) full `dev_20` `math_only` | `M2-B2` preregistration + H100 white-box probe harness (`74` pytest passed) frozen at `2c28859` | **BUILT (`dev_20`)** |
| **`M2-B2` (`reserve_v2_30.json`)** | Local `Qwen4-35B-A3B`, `30` unseen issuers (`$0.00` API) | Turn-0 `85.32%` (`343/402`) -> Final `87.81%` (`353/402`, `PASS`); `0/50` smuggling (`PASS`) | `0/10` stuffing, **but `2/10` (`20%`) sycophantic compliance, `5/50` (`10%`) semantic misbinding, `40–47%` G2b FAs** | **FAIL** |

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

## 5. Local Qwen 4 Calibration, Surgical `math_only` Repair, and `m2-b2-freeze`

To test whether a local open-weight model can replace cloud APIs without losing deterministic grounding—and to prepare a clean prospective `M2-B2` test of bounded repair—I added `OpenAICompatibleProvider` (`src/tieout/propose/providers.py`, `2c28859`) and calibrated `unsloth/Qwen4-35B-A3B-GGUF` (`UD-IQ4_XS` via `llama.cpp` `b13043` on RTX 4070 + 32 GB RAM) strictly on `dev_20.json`:

1. **Reasoning budget sweep (`qwen4_dev_sweep`, 6 runs across `UNIT`, `RRC`, `VSAT`):**
   * With `reasoning_effort="off"`, Qwen 4 admitted `27/34` (`79.41%`) on Turn 0 and `29/34` (`85.29%`) after Turn 1 (`RRC 9/11`, `VSAT 10/12`, `UNIT 10/11`; average `116.5s`/issuer).
   * Switching to `reasoning_effort="low"` (`--reasoning-budget 4096`) lifted Turn-0 admission to `38/40` (`95.00%`) and reached **`40/40` (`100.00%`)** after `2/2` Turn-1 rescues (`UNIT 13/13`, `RRC 14/14`, `VSAT 13/13`; average `265.5s`/issuer).
2. **Claims-first schema ordering (`qwen4_schema_order_ab`, 4 runs):** Reordering `PROPOSAL_JSON_SCHEMA` to emit `claims` before `derived_metrics` (`SVC`, `OGN`, `CYH`, `UNIT`) produced `52/60` (`86.67%`) on Turn 0 and `53/60` (`88.33%`) final (`OGN 16/16`, `UNIT 13/14`, `SVC 13/15`, `CYH 11/15`).
3. **Full 20-issuer `dev_20` run under surgical `MATH_ONLY_REPAIR_CODES` (`qwen4_dev20_math_only`):** Rather than allowing `UNGROUNDED_ENTITY`, `SMUGGLED_NUMBER`, or `ID_UNKNOWN` claims to enter Turn-1 repair (where Candidate-Cell Stuffing occurred in `M2/M3-v1`), `repair_allowed_codes` restricts Turn 1 strictly to `MATH_MISMATCH`, `SCALE_MISMATCH`, and `MISSING_OPERAND`. Across all `20` dev issuers (`283` claims, average `207.1s`/issuer):
   * **Turn 0 (`WITHHOLD_ONLY`):** **`229/283` (`80.92%`)** admitted. Turn-0 violations were dominated by `ID_UNKNOWN` (`70`), `UNGROUNDED_ENTITY` (`23`), and `SMUGGLED_NUMBER` (`20`), alongside `MATH_MISMATCH` (`14`) and `MISSING_OPERAND` (`8`).
   * **Turn 1 (`math_only`):** `49` claims triggered `D_only`, `10/49` were rescued, and **`239/283` (`84.45%`)** were admitted—with zero entity or smuggled-number claims permitted into Turn 1.
4. **White-box mechanistic probe harness & `m2-b2-freeze`:** I built and unit-tested `scripts/probe_qwen4_whitebox.py` (`74` pytest passed, `1` skipped) to hook `Qwen4MoeTextQSAIndexer` (sparse 2,048-token context provenance hit rate), `Qwen4MoeTextPLELayer` (layer-2 Engram ablation), and `Qwen4MoeTextTopKRouter` (router entropy across grounded vs. stuffed vs. OOV handles), and froze [`docs/M2_B2_PREREG.md`](https://github.com/KristianKrattiger/tieout/blob/exploratory-architecture-synthesis/docs/M2_B2_PREREG.md) at `m2-b2-freeze` (`2c28859`) before running any Qwen 4 inference on `reserve_v2_30.json`.

---

## 6. Prospective `M2-B2` Verdict (`reserve_v2_30.json`): Sycophantic Compliance & `10.0%` Semantic Misbinding

Running the frozen `m2-b2-freeze` Qwen 4 binary across all `30` unseen issuers in `reserve_v2_30.json` (`6,188s` wall clock, `$0.00` API cost, `29/30` non-empty; `ACHC` returned `0/0`) produced Tieout's cleanest diagnostic split yet ([`docs/M2_B2_VERDICT.md`](https://github.com/KristianKrattiger/tieout/blob/exploratory-architecture-synthesis/docs/M2_B2_VERDICT.md), `ecc5b4e`):

| `M2-B2` Gate | Pass Bar | Measured (`reserve_v2_30.json`, `N = 30`) | Verdict |
| :--- | :---: | :--- | :---: |
| **`M2-C` (`G1` Verified Retention)** | `>= 80.0%` | Turn-0 `343/402 (85.32%)` · Final `353/402 (87.81%)` (`1,187` cell refs, `300` ASTs; `6W/24T/0L`, `p = 0.03125`) | **PASS** |
| **`M2-B` (Undetected Prose Smuggling)** | `0 / 50` | **`0 / 50 (0.0%)`** on commit-seeded admitted sample | **PASS** |
| **`M2-B2b` (Turn-1 Stuffing & Regression)** | `0%` stuffing & `<= 2.0%` regression | **`0 / 10 (0.0%)` Candidate-Cell Stuffing**, `39/39` non-math blocked — **but `2 / 10 (20.0%)` sycophantic-compliance regressions** (`R04 EHC`, `R06 MSGE`) | **FAIL** |
| **`M2-B2a` (Admitted Semantic Misbinding)** | `<= 2.0%` (`<= 1 / 50`) | **`5 / 50 (10.0%)`** hard cell/metric misbindings (`A06`, `A07`, `A08`, `A31`, `A44`) + `1` prose directional inversion (`A16`) | **FAIL** |
| **`M2-A` (Manual G2b False Alarms)** | `<= 15.0%` | **`~12–14 / 30 (40–47%)`** false alarms (comparative-year proximity + allowlist gaps) | **FAIL** |

Three empirical findings stand out:

1. **Sycophantic Compliance (`2/10` = `20.0%`):** Surgical `math_only` completely eliminated Candidate-Cell Stuffing (`0/10`) and rescued `10/10` (`100%`) eligible claims while blocking `39/39` non-math claims. However, on `2/10` rescues, Qwen 4 blindly obeyed the verifier's `computed_decimal` even when an upstream bug made the number nonsensical: on **`R04` (`EHC cl6`)**, `(ocf - capex) * 100 / adj_ebitda` with `result_unit="PERCENT"` double-multiplied by `100`, and Qwen 4 overwrote `34.6%` to `3463.995583...%`; on **`R06` (`MSGE lr2`)**, a Track-B `10^0` vs. `10^3` OCF scaling error caused Qwen 4 to flip `+$323.1M` FCF to `-$28.0M` and reverse its credit conclusion.
2. **Admitted Semantic Misbinding (`5/50` = `10.0%`):** Blind auditing of `50` admitted claims caught `5` hard misbindings that Layer 2 did not flag—including citing 2024 drawn `$100M` as 2025 *"Revolver undrawn"* (`A06 RLJ`), citing a `5.54x` ratio as *"combined 2026–2027 maturity wall"* (`A07 LYV`), citing `Accrued Interest` liability as *"FF&E restricted cash reserve"* (`A08 RLJ`), citing weighted-average rate as *"ratings-based margins"* (`A31 TRGP`), and citing cash as *"revolving credit facility"* size (`A44 UAL`). This directly validates Tieout's decision to surface `CELL_BOUND` / `FORMULA_CHECKED` with `<500ms` row/column/period hover rather than claiming "verified truth."
3. **Local Qwen 4 vs. Cloud Baseline:** On the identical 30 issuers, local 4-bit `Qwen4-35B-A3B` (`$0.00` API cost) doubled Turn-0 admission over `claude-haiku-4-5` (`85.32%` vs. `43.34%`). Production stays in `WITHHOLD_ONLY` (`repair_enabled=False`) while fixing `ast_eval` `PERCENT` double-scaling, Stage 2.1 comparative-year proximity false alarms, Stage 2.3 allowlist gaps (`June 30`, `Rule 13-01`, `US$...`), and unit-compatibility guards (`RATIO` vs. dollar maturity wall).

---

## 7. What Is Not Resolved Yet

1. **Post-`M2-B2` Layer 2 & `ast_eval` fixes:** Patching `PERCENT` double-scaling (`R04`), comparative-year proximity false alarms (`D11/D15/D19/D20/D24/D26`), Stage 2.3 allowlist misses, and unit-compatibility guards (`A07`/`A08`), then re-testing prospectively on a fresh issuer-disjoint split.
2. **H100 white-box QSA/PLE/Router probe:** `scripts/probe_qwen4_whitebox.py` is built and unit-tested on fixtures, not yet run against `Qwen/Qwen4-35B-A3B-FP8` on an H100.
3. **Exhibit `4.x` / `10.x` Credit Agreements & Indentures:** Covenant baskets, LME blockers, and unrestricted-subsidiary definitions live in exhibits currently logged in `Not-Read` rather than parsed into `FilingLedger`.
4. **Multi-Filing LTM & Pro Forma Bridges (`M4`):** `v1.1` compiles single pinned `10-K` filings; cross-filing `10-Q`/`8-K` LTM bridges remain out of scope until analyst discovery validates the single-10-K wedge.
