"""Direction-aware, cost-reconciled strategy attribution for SHREEK research."""
from __future__ import annotations

from dataclasses import dataclass
from math import isclose, isfinite
from typing import Iterable

from core.backtest_engine import BacktestTrade


@dataclass(frozen=True)
class StrategyDirectionRow:
    strategy: str
    direction: str
    trades: int
    wins: int
    losses: int
    flats: int
    gross_pnl: float
    spread_cost: float
    slippage_cost: float
    commission_cost: float
    total_cost: float
    net_pnl: float
    expectancy: float
    profit_factor: float | None


def attribute_by_strategy_and_direction(
    trades: Iterable[BacktestTrade],
) -> tuple[StrategyDirectionRow, ...]:
    """Group completed trades by tag and BUY/SELL without changing strategy logic.

    Cost components must reconcile to each trade's recorded total cost. This
    deliberately rejects legacy/unitemized costs rather than treating missing
    spread, slippage, or commission observations as zero.
    """
    groups: dict[tuple[str, str], list[BacktestTrade]] = {}
    for trade in trades:
        strategy = trade.tag.strip() if isinstance(trade.tag, str) else ""
        strategy = strategy or "UNTAGGED"
        direction = getattr(trade.direction, "value", trade.direction)
        if direction not in ("BUY", "SELL"):
            raise ValueError("trade direction must be BUY or SELL")
        numeric = (
            trade.gross_pnl, trade.costs, trade.net_pnl,
            trade.spread_cost, trade.slippage_cost, trade.commission_cost,
        )
        if any(type(value) not in (int, float) or not isfinite(float(value)) for value in numeric):
            raise ValueError("trade P&L and cost components must be finite numbers")
        components = (
            float(trade.spread_cost),
            float(trade.slippage_cost),
            float(trade.commission_cost),
        )
        if any(value < 0 for value in components) or trade.costs < 0:
            raise ValueError("trade costs must be non-negative")
        if not isclose(sum(components), float(trade.costs), rel_tol=1e-9, abs_tol=1e-9):
            raise ValueError("trade cost components do not reconcile to total cost")
        if not isclose(
            float(trade.gross_pnl) - float(trade.costs),
            float(trade.net_pnl),
            rel_tol=1e-9,
            abs_tol=1e-9,
        ):
            raise ValueError("trade gross P&L minus costs does not reconcile to net P&L")
        groups.setdefault((strategy, direction), []).append(trade)

    rows: list[StrategyDirectionRow] = []
    for (strategy, direction), group in groups.items():
        gross = sum(float(trade.gross_pnl) for trade in group)
        spread = sum(float(trade.spread_cost) for trade in group)
        slippage = sum(float(trade.slippage_cost) for trade in group)
        commission = sum(float(trade.commission_cost) for trade in group)
        total_cost = spread + slippage + commission
        net = sum(float(trade.net_pnl) for trade in group)
        wins = sum(trade.net_pnl > 0 for trade in group)
        losses = sum(trade.net_pnl < 0 for trade in group)
        losing_total = abs(sum(float(trade.net_pnl) for trade in group if trade.net_pnl < 0))
        winning_total = sum(float(trade.net_pnl) for trade in group if trade.net_pnl > 0)
        rows.append(
            StrategyDirectionRow(
                strategy=strategy,
                direction=direction,
                trades=len(group),
                wins=wins,
                losses=losses,
                flats=len(group) - wins - losses,
                gross_pnl=gross,
                spread_cost=spread,
                slippage_cost=slippage,
                commission_cost=commission,
                total_cost=total_cost,
                net_pnl=net,
                expectancy=net / len(group),
                profit_factor=(winning_total / losing_total) if losing_total > 0 else None,
            )
        )
    return tuple(sorted(rows, key=lambda row: (row.strategy, row.direction)))
