# SHREEK Research-to-V6 Execution Roadmap
**Status:** Adopted engineering roadmap — documentation proposal  
**Date:** 2026-11-13  
**Repository:** `ahmedelsadek001-pixel/shreek9scalp`  
**Baseline:** PR #18 candidate; this document does not authorize merge, release, broker routing, or live trading.

## 1. Purpose and governing principles

This roadmap converts the approved nine-part proposal into an implementation and evidence sequence aligned with the current SHREEK V5.2/V5.3 architecture.

Non-negotiable rules:

1. Preserve the current strategy implementation as an immutable research baseline. Experimental strategy changes belong in isolated candidates with distinct source/configuration identities.
2. Separate software implementation, research evidence, DEMO execution evidence, and live authorization. Passing one does not imply another.
3. Missing, stale, malformed, contradictory, or unauthenticated evidence is a failed gate (fail closed).
4. Never tune thresholds, sample windows, costs, or acceptance criteria after inspecting final holdout results.
5. No broker order transport or live execution is enabled by this roadmap.
6. No direct edits to `main` or `v5.1-development`; changes proceed through isolated branches and reviewable PRs.

## 2. Current verified baseline and limitations

The 2026-11-13 PR #18 reproducibility record reports 176 OOS trades and +307.89 research units for the fixed 0.03-lot Breakout + Retest study, but statistical certification FAILED: the 95% expectancy interval crosses zero, the block-bootstrap lower bound is negative, and the non-positive bootstrap mean rate is 8.7%. Configured spread, slippage and commission are assumptions, not independently observed broker costs. No historical Bid/Ask replay or new OOS study using the changed engine semantics has been demonstrated. No MT5 DEMO or live order was used.

Therefore V5.2 is not certified, V5.3 remains in progress, and V6.0 live-readiness is not established.

## 3. Workstream A — Edge validation

- Freeze source, configuration, data and study identities by immutable commit/hash.
- Preserve the current strategy as an immutable baseline. Any entry/exit/filter change belongs in an isolated candidate.
- Attribute all four strategies independently on equivalent eligible periods and cost assumptions.
- Report BUY and SELL separately; treat any long/short difference as a hypothesis, not a permanent rule.
- Pre-register sample-size rationale, net expectancy interval, PF/drawdown criteria, positive OOS-window requirements, bootstrap method/block length/seeds, multiple-testing accounting and DSR procedure before inspecting holdout results.
- Do not invent universal PF or trade-count thresholds. Derive and freeze them from the risk mandate and statistical design.
- A positive aggregate P&L is not acceptance. Every pre-registered criterion must pass on untouched chronological evidence after realistic costs.

## 4. Workstream B — Broker data and execution-cost realism

- Acquire broker-specific XAUUSD tick data containing Bid and Ask, with source, symbol, server timezone policy, retrieval interval and integrity metadata.
- Preserve original bytes read-only and hash every raw and derived dataset.
- Validate monotonic timestamps, duplicates, gaps, invalid/crossed quotes, stale quotes, session boundaries and contract metadata.
- Replay BUY entries/exits on the correct Ask/Bid sides and SELL entries/exits on the correct Bid/Ask sides.
- Model time-varying spread from observed quotes. Separate observed, configured and stressed slippage; include commission and swap where applicable.
- Reconcile gross P&L, spread, slippage, commission, swap and net P&L trade by trade.
- OHLC-only tests remain diagnostic, not execution proof. A parser or hash cannot authenticate who supplied a file.

**Gate B:** no broker-realistic execution claim until source provenance and completeness are independently checked and replay reconciles.

## 5. Workstream C — Risk controls

Keep controls above strategy logic: symbol allowlist; daily trade/loss and total drawdown stops; consecutive-loss and open-position caps; aggregate exposure limits; stop-distance/contract-aware sizing; maximum lot cap; spread and quote-age limits; valid session checks; durable kill switches; fail-closed handling of unknown account state and malformed prices.

## 6. Workstream D — Execution state and recovery

Persist intent before transport; use unique intent IDs; model CREATED, SUBMITTED, ACKNOWLEDGED, PARTIALLY_FILLED, FILLED, REJECTED, CANCELLED and UNKNOWN states. After timeout/restart/disconnect, reconcile broker orders, deals and positions before any retry. Test crashes, delayed acknowledgements, partial fills, duplicate callbacks and manual broker changes. Uncertainty must end blocked or reconciled, never in duplicate exposure.

## 7. Workstream E — AI boundary

AI remains advisory-only and outside order authorization. Deterministic strategy, risk and execution code owns decisions and broker commands. Historical AI inputs must be timestamped and available at simulated decision time; otherwise AI is excluded from backtests.

## 8. Workstream F — DEMO forward/shadow validation

Freeze duration, minimum eligible trades, sessions, source/config identities, broker metadata, order/volume/risk limits and acceptance criteria before starting. Measure implementation shortfall and reconcile acknowledgements, fills, rejections, partial fills, latency, spread, slippage and recovery. DEMO success never grants live authority.

## 9. Workstream G — Monitoring

Persist structured decision, risk, order, fill and reconciliation journals. Monitor feed/terminal health, rolling performance, drawdown, fill deviation, rejection rate, stale data and availability. Stop new entries on hard safety violations or confirmed data/execution drift.

## 10. Workstream H — Engineering quality

Keep PR #18 Draft until code, evidence and review requirements are met. Re-run research when engine semantics change. Preserve source archive, commit/tree identity, study specification, raw/derived hashes, configuration, dependencies, CI provenance and captured outputs. A security-scan file count is not a dead-code count. CI success does not prove profitability or broker realism.

## 11. Workstream I — V6.0 release gate

Track separately: software complete, research certified, DEMO validated and live authorized. Every mandatory gate is PASS / FAIL / NOT VERIFIED; NOT VERIFIED is treated as FAIL. Live authorization requires separate explicit operator approval after all prior gates pass.

## 12. Ordered implementation sequence

1. Freeze baseline and publish a pre-registration template.
2. Build isolated strategy-attribution harness and candidate reports.
3. Verify broker tick provenance and implement Bid/Ask replay.
4. Re-run chronological WFO, untouched holdout, DSR and dependence-aware robustness.
5. Complete risk-control and recovery tests.
6. Verify AI isolation and deterministic fallback.
7. Run the frozen DEMO forward/shadow protocol.
8. Complete monitoring, security review and immutable evidence package.
9. Evaluate V6.0 only after every gate passes.

Parallel engineering is allowed only where dependencies are respected and no unsafe execution authority is introduced.

## References

- Bailey & López de Prado (2014), Deflated Sharpe Ratio: https://doi.org/10.3905/jpm.2014.40.5.094
- Perold (1988), Implementation Shortfall: https://doi.org/10.3905/jpm.1988.409150
- MetaTrader 5 Python integration: https://www.mql5.com/en/docs/python_metatrader5
- Project evidence: `docs/V5_2_XAUUSD_2026_11_13_REPRODUCIBILITY.md`

**Governance:** Documentation and research preparation only. No order, DEMO, release or live authority is granted.
