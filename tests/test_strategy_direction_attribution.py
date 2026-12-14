import pytest

from core.backtest_engine import BacktestTrade
from core.enums import Direction
from research.strategy_direction_attribution import attribute_by_strategy_and_direction


def trade(tag, direction, gross, spread, slippage, commission):
    cost = spread + slippage + commission
    return BacktestTrade(
        None, None, None, direction, 100.0, 101.0, 0.03,
        gross, cost, gross - cost, "TP", tag, (),
        spread, slippage, commission,
    )


def test_groups_each_strategy_and_direction_with_reconciled_costs():
    rows = attribute_by_strategy_and_direction([
        trade("BREAKOUT", Direction.BUY, 12.0, 1.0, 0.5, 0.5),
        trade("BREAKOUT", Direction.BUY, -4.0, 1.0, 0.5, 0.5),
        trade("BREAKOUT", Direction.SELL, 5.0, 0.5, 0.25, 0.25),
        trade("FVG", Direction.SELL, 3.0, 0.5, 0.25, 0.25),
    ])
    assert [(row.strategy, row.direction) for row in rows] == [
        ("BREAKOUT", "BUY"), ("BREAKOUT", "SELL"), ("FVG", "SELL")
    ]
    buy = rows[0]
    assert buy.trades == 2
    assert buy.wins == 1
    assert buy.losses == 1
    assert buy.gross_pnl == pytest.approx(8.0)
    assert buy.total_cost == pytest.approx(4.0)
    assert buy.net_pnl == pytest.approx(4.0)
    assert buy.expectancy == pytest.approx(2.0)
    assert buy.profit_factor == pytest.approx(10.0 / 6.0)


def test_profit_factor_is_unavailable_without_a_losing_trade():
    rows = attribute_by_strategy_and_direction([
        trade("OB", Direction.BUY, 5.0, 0.5, 0.25, 0.25)
    ])
    assert rows[0].profit_factor is None


def test_rejects_unitemized_costs_and_inconsistent_net_pnl():
    legacy = BacktestTrade(
        None, None, None, Direction.BUY, 100.0, 101.0, 0.03,
        5.0, 1.0, 4.0, "TP", "OB"
    )
    with pytest.raises(ValueError, match="do not reconcile"):
        attribute_by_strategy_and_direction([legacy])

    inconsistent = BacktestTrade(
        None, None, None, Direction.BUY, 100.0, 101.0, 0.03,
        5.0, 1.0, 3.0, "TP", "OB", (), 0.5, 0.25, 0.25
    )
    with pytest.raises(ValueError, match="does not reconcile to net"):
        attribute_by_strategy_and_direction([inconsistent])


def test_rejects_unknown_direction():
    invalid = BacktestTrade(
        None, None, None, "HOLD", 100.0, 101.0, 0.03,
        5.0, 0.0, 5.0, "TP", "OB"
    )
    with pytest.raises(ValueError, match="direction"):
        attribute_by_strategy_and_direction([invalid])
