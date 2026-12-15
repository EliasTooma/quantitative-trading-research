"""Stock V4, 43K.8H simulation wrapper extracted from the research notebook.
Run in the authorized upstream notebook namespace only. The original outer
function provided capital and halt_keys. Supply those as keyword arguments.
The aggregate analysis does not import this file.
"""
def simulate_case(strategy, frequency, policy, *, halt_keys, capital=5000.0):

    key = (strategy, frequency)

    target = TARGETS43K7B[strategy]

    assert target.index.equals(
        ENGINE_SIGNALS43K8B
    )

    assert target.columns.equals(
        ENGINE_ASSETS43K8B
    )

    if key in halt_keys:

        curve = simulate43K8F(

            ENGINE_INPUTS43K8B,

            target.to_numpy(dtype=float),

            frequency=frequency,

            initial_cash=capital,

            fee_rate=(
                float(FEE38)
                * policy["cost"]
            ),

            slip_rate=(
                float(SLIPPAGE38)
                * policy["cost"]
            ),

            missing_terminal_policy="STRICT",

            distribution_settlement_lag=(
                policy["distribution"]
            ),

            terminal_settlement_lag=(
                policy["terminal"]
            ),

            schedule_offset=0,

            halt_policy=HALT_POLICY43K8F
        )

    else:

        curve = simulate_strategy43K8B(

            strategy,

            frequency=frequency,

            initial_cash=capital,

            cost_multiplier=policy["cost"],

            missing_terminal_policy="STRICT",

            distribution_settlement_lag=(
                policy["distribution"]
            ),

            terminal_settlement_lag=(
                policy["terminal"]
            )
        )

    return curve


def load_policies(path):
    """Convert published multiplier and lag columns to notebook keys and types."""
    import csv
    def lag(raw):
        return None if raw.strip() == "" else int(raw)
    policies = {}
    with open(path, newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            name = row["Scenario"]
            if name in policies:
                raise ValueError("Duplicate scenario")
            policies[name] = dict(cost=float(row["cost_multiplier"]),
                                  distribution=lag(row["distribution_lag"]),
                                  terminal=lag(row["terminal_lag"]))
    return policies
