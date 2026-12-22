# Reproduce the public analysis

From the repository root, use Python 3.12 in a fresh virtual environment. After activating it, run

```sh
python -m pip install -r requirements.txt
python verify.py
```

The [runner](verify.py) checks the Study 15 manifest, reconciles results across Studies 16–20, checks Treasury timing and tests a factor regression against an independent covariance calculation. It also runs the nine analysis scripts for Studies 12–20 in a temporary directory and rebuilds 12 figures. It checks figure generation and numerical assertions. Image bytes can differ across platforms. No account, market data download or broker connection is required.

## Interactive results

Open [explorer.html](explorer.html) locally in a browser with JavaScript enabled. All ten comparisons are embedded. To rebuild it from the Study 19 comparison and annual tables and Study 20 summary, run `python tools/explorer.py`. The tests compare the rebuilt page with the committed copy.

## Optional private factor replication

Readers with authorized daily inputs can recompute the [factor supplement](research/factor-attribution.md) outside the repository. Install `pyarrow==19.0.1` in the same environment. Supply three Parquet files with matching dates and decimal returns (1% = 0.01).

| File | Required columns |
|---|---|
| paths.parquet | Date, Strategy, Position_Limit, Policy, Daily Return |
| three.parquet | Date, MKT-RF, SMB, HML, RF |
| six.parquet | Date, MKT-RF, SMB, HML, RMW, CMA, MOM, RF |

Use the original five full-yield portfolios, with one row per session per strategy configuration, and one row per date for each factor file. Use a datetime column for Date. Run the following from a separate private working directory, replacing the script location with its actual path.

```sh
python path/to/tools/factors.py paths.parquet three.parquet six.parquet estimates.csv
```

The resulting CSV can be compared by Asset, Model and HAC Lag with [the reference estimates](research/factor-estimates.csv). The public suite tests the estimator and aggregate identities. Full replay from security data requires separately licensed inputs and the upstream notebook environment. See [data sources and limits](DATA.md).
