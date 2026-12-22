# Data provenance and access

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research, including Stock V4's historical portfolio analysis. This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.

| Source | Use | What readers can verify here |
|---|---|---|
| Early ETF, crypto and stock experiments | Strategy prototypes, deployment and selected universes | The [individual studies](README.md) describe their own samples and assumptions. The [50-stock audit](research/09-stock-v4-historical-audit.md) used yfinance. Its ticker list does not define the later historical universe. |
| CRSP US stock data via WRDS | Historical membership, security returns, corporate events and fund controls for the later Stock V4 work | Portfolio summaries and selected research code. The [historical alignment](research/14-stock-v4-capital-deployment.md) covers 782 security columns over 2,766 sessions. The eligible set varies by date. |
| TAQ and issuer announcement | Historical trading interruption | [Study 12](research/12-stock-v4-rebalancing.md) discusses the REGN case and evidence limits. |
| [FRED DGS3MO](https://fred.stlouisfed.org/series/DGS3MO) and [ALFRED](https://alfred.stlouisfed.org/series/downloaddata?seid=DGS3MO) | Three-month Treasury yield proxy and real-time archive dates | [Timing differences](research/17-rate-timing.csv) and [reinvestment results](research/17-stock-v4-cash.md). Actual account interest may differ. |
| [Kenneth R. French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) | Industry definitions and US daily three-factor, five-factor and momentum series | [Regression estimates](research/factor-estimates.csv) and [estimation code](tools/factors.py). The archived series may differ from later downloads. |

## Reuse and evidence limits

Review the [WRDS terms](https://wrds-www.wharton.upenn.edu/users/tou/), the applicable institutional subscription and each provider's terms before obtaining or reusing inputs. This repository grants no rights to third-party data. Restricted input files, daily security histories, account details and private execution records are excluded.

The selection and allocation logic appears in [Study 16](research/16-original-source.py). The [cash engine](research/17-cell-175-engine.py) shows how cash interest enters the accounts. These notebook extracts depend on upstream state. The original allocation grids did not retain all daily histories. Later reconstructions matched reported controls, but aggregate agreement cannot establish identical historical trades. A stock mentioned in a screening or halt example does not establish its weight in a particular portfolio.

[Public verification instructions](REPRODUCE.md) · [Research brief](BRIEF.md)
