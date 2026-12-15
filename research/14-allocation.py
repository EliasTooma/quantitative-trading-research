"""Stock V4 stage 43K.8I.1 allocation function and five original test cases."""
import numpy as np
import pandas as pd

def expand_weights(
    original,
    industries,
    desired,
    stock_cap,
    industry_cap
):

    weights = np.asarray(
        original,
        dtype=float
    ).copy()

    original_total = float(weights.sum())

    assert np.isfinite(weights).all()
    assert weights.min() >= -1e-9

    selected = np.flatnonzero(
        weights > 1e-10
    )

    if len(selected) == 0:
        return weights

    if original_total >= desired - 1e-10:
        return weights

    w = weights[selected].copy()

    labels = industries[selected]

    if pd.isna(labels).any():

        raise ValueError(
            "Selected security missing historical industry."
        )

    labels = np.asarray(
        [str(x).strip() for x in labels]
    )

    if any(
        x.upper() in {
            "", "UNKNOWN", "NOAVAIL", "NAN", "<NA>"
        }
        for x in labels
    ):

        raise ValueError(
            "Unknown industry among selected securities."
        )

    if w.max() > stock_cap + 1e-7:

        raise ValueError(
            "Original target exceeds configured stock cap."
        )

    unique_industries = np.unique(labels)

    groups = [
        np.flatnonzero(labels == label)
        for label in unique_industries
    ]

    for group in groups:

        if w[group].sum() > industry_cap + 1e-7:

            raise ValueError(
                "Original target exceeds industry cap."
            )

    # Increase only the weights of existing holdings.
    # Preserve relative weights until a constraint binds.

    for iteration in range(50):

        remaining = desired - float(w.sum())

        if remaining <= 1e-10:
            break

        available = np.maximum(
            stock_cap - w,
            0.0
        )

        for group in groups:

            room = max(
                industry_cap
                - float(w[group].sum()),
                0.0
            )

            if room <= 1e-10:
                available[group] = 0.0

        active = available > 1e-10

        if not active.any():
            break

        basis = np.where(
            active,
            w,
            0.0
        )

        if basis.sum() <= 1e-12:
            break

        requested = (
            remaining * basis / basis.sum()
        )

        addition = np.minimum(
            requested,
            available
        )

        for group in groups:

            room = max(
                industry_cap
                - float(w[group].sum()),
                0.0
            )

            requested_group = float(
                addition[group].sum()
            )

            if requested_group > room:

                addition[group] *= (
                    room / requested_group
                )

        if addition.sum() <= 1e-11:
            break

        w += addition

    weights[selected] = w

    assert weights.min() >= -1e-9

    assert (
        weights.max()
        <= stock_cap + 1e-7
    )

    assert weights.sum() <= 1.0 + 1e-7

    assert (
        weights.sum()
        >= original_total - 1e-7
    )

    assert (
        weights.sum()
        <= max(original_total, desired) + 1e-7
    )

    for group in groups:

        assert (
            w[group].sum()
            <= industry_cap + 1e-7
        )

    assert np.array_equal(
        weights > 1e-10,
        original > 1e-10
    )

    return weights

if __name__ == "__main__":
    sector_cap = .30
    tests = [

        (
            np.array([0.05, 0.05, 0.05, 0.05]),
            np.array(["A", "B", "C", "D"]),
            1.00,
            0.15,
            0.60
        ),

        (
            np.array([0.05, 0.05, 0.05]),
            np.array(["A", "A", "A"]),
            1.00,
            0.15,
            0.30
        ),

        (
            np.zeros(4),
            np.array(["A", "B", "C", "D"]),
            1.00,
            0.15,
            0.00
        ),

        (
            np.array([0.10, 0.10, 0.10, 0.10]),
            np.array(["A", "B", "C", "D"]),
            0.50,
            0.15,
            0.50
        ),

        (
            np.array([0.12] * 6),
            np.array(["A", "B", "C", "D", "E", "F"]),
            1.00,
            0.12,
            0.72
        )
    ]

    for number, test in enumerate(tests, 1):

        w, groups, desired, cap, expected = test

        outcome = expand_weights(
            w, groups, desired, cap, sector_cap
        )

        np.testing.assert_allclose(
            outcome.sum(),
            expected,
            atol=1e-8,
            rtol=0
        )

    print("Five allocation tests passed.")
