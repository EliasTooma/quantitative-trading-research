import numpy as np
import pandas as pd

def execute38(
    cash,
    quantity,
    prices,
    target,
    fee_rate,
    slip_rate
):

    quantity = quantity.copy()

    held = quantity > 1e-12

    valid = (
        np.isfinite(prices)
        & (prices > 0)
    )

    if np.any(held & ~valid):

        raise ValueError(
            "Missing opening price for held asset"
        )

    if np.any((target > 0) & ~valid):

        raise ValueError(
            "Missing opening price for target asset"
        )

    safe_prices = np.where(
        valid, prices, 0.0
    )

    equity_before = (
        cash
        + np.dot(quantity, safe_prices)
    )

    # Reserve enough capital for modeled costs.
    # This keeps opening target weights within limits.

    budget = equity_before * (
        1 - 2 * (fee_rate + slip_rate)
    )

    desired = np.divide(
        target * budget,
        safe_prices,
        out=np.zeros_like(quantity),
        where=valid
    )

    orders = 0
    fees = 0.0
    slippage = 0.0
    traded = 0.0

    # Sell first.

    sells = np.maximum(
        quantity - desired, 0.0
    )

    sells[sells < 1e-12] = 0

    sell_reference = sells * safe_prices

    sell_gross = (
        sell_reference * (1 - slip_rate)
    )

    sell_fees = sell_gross * fee_rate

    cash += (
        sell_gross - sell_fees
    ).sum()

    quantity -= sells

    orders += int((sells > 0).sum())
    fees += sell_fees.sum()

    slippage += (
        sell_reference - sell_gross
    ).sum()

    traded += sell_reference.sum()

    # Buy second, scaled to available cash.

    buys = np.maximum(
        desired - quantity, 0.0
    )

    buys[buys < 1e-12] = 0

    buy_reference = buys * safe_prices

    required_cash = (
        buy_reference
        * (1 + slip_rate)
        * (1 + fee_rate)
    ).sum()

    if required_cash > 0:

        scale = min(
            1.0,
            max(cash, 0.0) / required_cash
        )

        buys *= scale

    buy_reference = buys * safe_prices

    buy_gross = (
        buy_reference * (1 + slip_rate)
    )

    buy_fees = buy_gross * fee_rate

    cash -= (
        buy_gross + buy_fees
    ).sum()

    quantity += buys

    orders += int((buys > 0).sum())
    fees += buy_fees.sum()

    slippage += (
        buy_gross - buy_reference
    ).sum()

    traded += buy_reference.sum()

    assert cash >= -1e-7
    assert (quantity >= -1e-12).all()

    equity_after = (
        cash
        + np.dot(quantity, safe_prices)
    )

    # Every dollar lost during execution must
    # reconcile to modeled fees and slippage.

    assert np.isclose(
        equity_before - equity_after,
        fees + slippage,
        atol=1e-7,
        rtol=1e-9
    )

    return {
        "cash": cash,
        "quantity": quantity,
        "orders": orders,
        "fees": fees,
        "slippage": slippage,
        "traded": traded,
        "equity_before": equity_before,
        "equity_after": equity_after
    }

# ------------------------------------------------------------
# 9. Synthetic accounting tests
# ------------------------------------------------------------

print("\n===== SYNTHETIC ACCOUNTING TESTS =====")

test_prices = np.array([100., 50.])
test_qty = np.zeros(2)

test = execute38(
    5000.,
    test_qty,
    test_prices,
    np.array([.40, .30]),
    FEE38,
    SLIPPAGE38
)

assert test["orders"] == 2
assert test["cash"] > 0
assert test["equity_after"] < 5000

liquidated = execute38(
    test["cash"],
    test["quantity"],
    test_prices,
    np.zeros(2),
    FEE38,
    SLIPPAGE38
)

assert liquidated["orders"] == 2

assert np.allclose(
    liquidated["quantity"], 0
)

assert np.isclose(
    liquidated["cash"],
    5000
    - test["fees"]
    - test["slippage"]
    - liquidated["fees"]
    - liquidated["slippage"]
)

zero_cost = execute38(
    5000.,
    test_qty,
    test_prices,
    np.array([.50, .50]),
    0.,
    0.
)

assert np.isclose(zero_cost["cash"], 0)
assert np.isclose(
    zero_cost["equity_after"], 5000
)

try:

    execute38(
        5000.,
        test_qty,
        np.array([np.nan, 50.]),
        np.array([.40, .30]),
        FEE38,
        SLIPPAGE38
    )

except ValueError:

    pass

else:

    raise AssertionError(
        "Missing price protection failed"
    )

print("Buy accounting: PASS")
print("Sell accounting: PASS")
print("Round-trip reconciliation: PASS")
print("Zero-cost execution: PASS")
print("Missing price protection: PASS")

# ------------------------------------------------------------
# 10. Continuous portfolio backtest
# ------------------------------------------------------------

def backtest38(
    targets,
    start,
    end,
    frequency,
    cost_multiplier=1
):

    dates = C38.loc[start:end].index

    open_values = O38.loc[dates].to_numpy()
    close_values = C38.loc[dates].to_numpy()

    # Targets calculated at previous session close.

    prior_targets = (
        targets.reindex(C38.index)
        .shift(1)
        .loc[dates]
        .to_numpy()
    )

    prior_eligible = (
        E38.shift(1, fill_value=False)
        .loc[dates]
        .to_numpy()
    )

    cash = CAPITAL38
    quantity = np.zeros(len(SYMBOLS38))

    fee_rate = FEE38 * cost_multiplier
    slip_rate = SLIPPAGE38 * cost_multiplier

    history = []

    for i, date in enumerate(dates):

        opening = open_values[i]
        closing = close_values[i]

        valid_open = (
            np.isfinite(opening)
            & (opening > 0)
        )

        if np.any(
            (quantity > 1e-12)
            & ~valid_open
        ):

            raise ValueError(
                f"Missing held opening price: {date}"
            )

        safe_open = np.where(
            valid_open, opening, 0.0
        )

        opening_equity = (
            cash
            + np.dot(quantity, safe_open)
        )

        orders = 0
        fees = 0.0
        slip = 0.0
        traded = 0.0

        scheduled = i % frequency == 0

        # Exit assets that no longer meet the
        # historical data/liquidity eligibility rules.

        invalid_holdings = (
            (quantity > 1e-12)
            & ~prior_eligible[i]
        )

        if scheduled:

            target = prior_targets[i].copy()

            assert np.isfinite(target).all()

            assert not np.any(
                (target > 0)
                & ~prior_eligible[i]
            )

        elif invalid_holdings.any():

            target = (
                quantity * safe_open
                / opening_equity
            )

            target[invalid_holdings] = 0

        else:

            target = None

        if target is not None:

            result = execute38(
                cash,
                quantity,
                opening,
                target,
                fee_rate,
                slip_rate
            )

            cash = result["cash"]
            quantity = result["quantity"]
            orders = result["orders"]
            fees = result["fees"]
            slip = result["slippage"]
            traded = result["traded"]

            if scheduled:

                actual_open_weights = (
                    quantity * safe_open
                    / result["equity_after"]
                )

                assert (
                    actual_open_weights.max()
                    <= STOCK_CAP38 + 1e-8
                )

                for idx in SECTOR_INDEX38.values():

                    assert (
                        actual_open_weights[idx].sum()
                        <= SECTOR_CAP38 + 1e-8
                    )

                assert (
                    actual_open_weights.sum()
                    <= target.sum() + 1e-8
                )

        valid_close = (
            np.isfinite(closing)
            & (closing > 0)
        )

        if np.any(
            (quantity > 1e-12)
            & ~valid_close
        ):

            raise ValueError(
                f"Missing held closing price: {date}"
            )

        safe_close = np.where(
            valid_close, closing, 0.0
        )

        position_values = (
            quantity * safe_close
        )

        invested = position_values.sum()
        equity = cash + invested

        assert equity > 0
        assert cash >= -1e-7

        weights = position_values / equity

        max_sector = max(
            weights[idx].sum()
            for idx in SECTOR_INDEX38.values()
        )

        history.append({
            "Date": date,
            "Equity": equity,
            "Cash": cash,
            "Invested": invested,
            "Exposure": invested / equity,
            "Positions": int(
                (quantity > 1e-12).sum()
            ),
            "Maximum Stock Weight": weights.max(),
            "Maximum Sector Weight": max_sector,
            "Orders": orders,
            "Fees": fees,
            "Slippage": slip,
            "Traded Notional": traded,
            "Turnover": traded / opening_equity,
            "Scheduled Rebalance": scheduled
        })

    curve = pd.DataFrame(
        history
    ).set_index("Date")

    assert np.allclose(
        curve["Cash"] + curve["Invested"],
        curve["Equity"]
    )

    return curve

# ------------------------------------------------------------
