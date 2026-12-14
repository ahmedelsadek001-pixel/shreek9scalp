# SHREEK XAUUSD research pre-registration template

**Status:** INCOMPLETE — NOT EXECUTABLE  
**Rule:** Complete, review and hash this document before running the confirmatory study. Do not fill thresholds after viewing final holdout results.

## 1. Immutable candidate identity

- Baseline commit SHA: `9e1fc9fcd453ca62813e7bc64d97d2887de2ee12` (PR #18 research candidate; verify exact selected base before study)
- Strategy implementation/version: TBD
- Configuration SHA-256: TBD
- Dataset raw SHA-256 (M5/M15/H1 or quote feed): TBD
- Source manifest SHA-256: TBD
- Study specification SHA-256: generated after completion
- Dependency/lock identity: TBD

## 2. Research questions and hypotheses

For each of the four strategy components, state one primary hypothesis and the direction of the expected effect. Do not combine strategies until independent attribution is complete.

| Strategy ID | Exact entry/exit definition | Primary hypothesis | Primary outcome |
|---|---|---|---|
| Strategy 1 | TBD | TBD | TBD |
| Strategy 2 | TBD | TBD | TBD |
| Strategy 3 | TBD | TBD | TBD |
| Strategy 4 | TBD | TBD | TBD |

BUY and SELL are separate predeclared cohorts. Longer holding periods (including 1–4 hours) are candidate hypotheses and must be declared before inspecting confirmatory results.

## 3. Data and eligibility

- Broker legal/entity name and platform: TBD
- Server and exact symbol: TBD
- Tick export method/version and timestamp semantics: TBD
- Server UTC offset/DST policy: TBD
- Requested and actual UTC coverage: TBD
- Session and holiday policy: TBD
- Duplicate, gap, stale-quote and crossed-quote policy: TBD
- Minimum coverage and missing-data policy: TBD
- Contract size, tick size/value, digits, volume min/step: TBD
- Data license/permission: TBD

No broker source or cost field may be inferred from a filename or user-entered label. Unknown is not zero.

## 4. Execution and cost model

- BUY entry side: Ask; BUY exit side: Bid.
- SELL entry side: Bid; SELL exit side: Ask.
- Commission schedule and currency: TBD
- Swap/financing schedule: TBD
- Slippage model and provenance: TBD
- Latency and quote-age model: TBD
- Partial-fill and rejection model: TBD
- Cost sensitivity scenarios: TBD

Configured assumptions, simulated costs and independently observed costs must be labelled separately.

## 5. Chronological split and leakage controls

- Training window definition: TBD
- Validation window definition: TBD
- OOS window length and step: TBD
- Purge/embargo and label horizon: TBD
- Final untouched holdout interval: TBD
- Rule preventing holdout reuse: TBD
- Regime/session segmentation: TBD

## 6. Statistical acceptance criteria — freeze before results

- Minimum trades per strategy/direction: TBD, with power/precision rationale.
- Minimum positive chronological OOS windows: TBD.
- Net expectancy threshold and confidence interval method: TBD.
- Net Profit Factor threshold: TBD.
- Maximum drawdown / risk-of-ruin thresholds: TBD.
- Bootstrap method, block length rationale, simulations and seed: TBD.
- Multiple-testing family and number of trials: TBD.
- Deflated Sharpe Ratio procedure and acceptance threshold: TBD.
- Treatment of overlapping trades and serial dependence: TBD.
- Missing or insufficient sample disposition: FAIL / NOT VERIFIED.

Thresholds must be justified by the risk mandate and statistical design. Do not adopt convenient generic thresholds.

## 7. Strategy attribution outputs

For every strategy and separately for BUY/SELL, retain trade count, gross P&L, spread, slippage, commission, swap, net P&L, expectancy, Profit Factor, drawdown, MAE/MFE, OOS-window distribution and uncertainty intervals. Report combined results only after independent rows are available.

## 8. Decision and sign-off

- Data acceptance: NOT VERIFIED
- Source provenance: NOT VERIFIED
- Statistical criteria frozen: NO
- Holdout protected: NO
- Independent reviewer: TBD
- Operator approval: NOT GRANTED

A blank/TBD field means the confirmatory study is not authorized to run. This template does not grant broker, DEMO, release or live authority.
