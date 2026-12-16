"""Validate the original Cell 43B aggregate evaluation CSV; no backtests."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    args = p.parse_args()
    raw = args.csv.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if len(raw) != 4886484 or digest != "a94ed02ba2613acb654306124886939e84637559f0d2ac1e6521e8336ef5964a":
        raise ValueError("CSV does not match the documented original artifact")
    d = pd.read_csv(args.csv)
    assert d.shape == (8640, 39)
    keys = ["Strategy", "Scenario", "Period", "Cash Policy"]
    assert d[keys].nunique().tolist() == [45, 16, 4, 3]
    assert not d.duplicated(keys).any()
    assert not d.isna().any().any()
    assert np.isfinite(d.select_dtypes("number")).all().all()
    groups = d.groupby(keys[1:]).size()
    assert len(groups) == 192 and groups.eq(45).all()
    for c, n in [("Profitable", 8573), ("Research Target Pass", 1187)]:
        assert pd.api.types.is_bool_dtype(d[c])
        assert int(d[c].sum()) == n
    print("SHA-256:", digest)
    print(d.groupby(["Period", "Cash Policy"])[["Profitable", "Research Target Pass"]].sum())
    print("Full evaluation structure and count checks: PASS")

if __name__ == "__main__":
    main()
