# FIN360 AI — Module 09 | Insurance & Actuarial Analytics

Independent educational finance research, combining published Indian insurance disclosures with synthetic actuarial scenarios. This module is designed for a postgraduate finance learner with a B.Sc. (Hons.) Agriculture background. It is not an actuarial opinion, product quote, underwriting decision, statutory return or insurance recommendation.

## Research scope
- Historical FY25–FY26 ICICI Lombard (1/n basis) and LIC (standalone) disclosures, with distinct premium definitions.
- FY25 Indian insurance industry penetration, density and rounded sector premiums; primary-source register in `data/sources.csv` and `docs/SOURCE_REGISTER.csv`.
- Synthetic term-life mortality, net and gross annual premiums, health/motor payout examples, aggregate frequency/severity pricing.
- Five-cohort cumulative paid-claims triangle and volume-weighted chain-ladder reserve (no tail beyond 60 months).
- Synthetic underwriting ratios, illustrative financial position, quota-share reinsurance and capital stress proxy.
- Three fictional crop insurance units, historical PMFBY area-yield mechanics, farmer contribution and subsidy proxy.
- Paired compound Poisson/lognormal simulation, per-claim excess-of-loss recovery and cost percentiles.
- K-means anomaly scoring vs simple rules on synthetic holdout; no real fraud data or adjudication.

## Quick start (Windows CMD)
Download the complete ZIP and run the command in `docs/INSTALL.md`. Python 3.12 is sufficient; no third-party packages are required for the installer. Excel and Power BI Desktop are separate desktop applications. The full local kit contains fixed default inputs, prebuilt workbook and native PBIP templates. The optional workbook development exporter requires `artifact_tool` and is not run on Windows by default.

## Key results (default assumptions)
| Metric | Value |
|---|---:|
| Annual net / gross life premium | INR 2,774.56 / 3,843.19 |
| Outstanding paid-claims reserve | INR 1,552,845.79 |
| Gross / quota-share net combined ratio | 96.38% / 97.54% |
| Gross / net underwriting result | INR 750,000 / 357,000 |
| Base / +25% claims solvency proxy | 1.667x / 1.413x |
| Total synthetic crop claims | INR 41,496.64 |
| Simulated gross / XOL cost P99 | INR 1,187,314.21 / 1,015,378.81 |
| K-means / control-rule F1 | 75% / 100% (synthetic holdout) |

## Architecture
```mermaid
flowchart LR
 A[Published data] --> C[Python engine]
 B[Synthetic assumptions] --> C
 C --> D[CSV and SQLite]
 D --> E[Offline dashboard]
 D --> F[Power BI PBIP]
 A --> G[Excel master]
 B --> G
 C --> H[Reconciliation]
 G --> H
 E --> I[FIN360 launcher]
 F --> I
 G --> I
```

## Validation
44 model implementation checks, 37 automated tests, 15 SQL reports, 25 Excel sheets and 292 cached formula comparisons. Native PBIP has 12 pages, 49 visuals, 22 tables and 43 measures; structure validated, Windows rendering pending. Data and model scope are explicit. Excel scenario edits do not automatically alter Python results. Simulation and ML sheets are frozen snapshots. The installer refuses changed default input hashes before running. See `docs/LEARNING_GUIDE.md`, `docs/INTERVIEW.md`, and `docs/INSTALL.md`.

## Limitations
No genuine individual insurance policy, claims, mortality or insurer reserve-triangle data is supplied. The actuarial mortality curve is illustrative, not an insured population table. Life pricing excludes lapse, surrender, tax, commissions beyond stated loadings and capital costs. The simplified synthetic balance sheet is separate from the paid-claims reserve example. The historical solvency ratios are reported measures, whereas the stress calculation holds required capital constant and is not a regulatory calculation. PMFBY terms are historical teaching rules; notification, eligibility, subsidy conditions and actual unit yields matter. Simulation assumes independent claims, constant frequency and severity distributions, and ignores catastrophe correlation, inflation, reinstatement and credit risk. K-means results are not real-world fraud-detection performance. Public PDF screenshot requests could not be rendered by the web tool; figures are checked against publisher's indexed tables and official text.

## Public portfolio scope
Source-only research portfolio. Market data, input files, workbook, databases and outputs are deliberately omitted. Run the full local installation package for reproduction. Power BI refresh requires local analytical CSVs.

## Power BI Dashboard

The FIN360 AI Insurance & Actuarial Analytics platform includes 12 interactive analytical report pages covering insurance financial performance, premium pricing, claims reserving, solvency, reinsurance, Monte Carlo simulations and claims anomaly detection.

### Insurance Financial Analysis
![Financial Analysis](screenshots/01_lombard_financials.png)

### Life Insurance Premium Pricing
![Premium Pricing](screenshots/03_life_premium_pricing.png)

### Claims Reserving
![Claims Reserving](screenshots/05_chain_ladder_reserves.png)

### Solvency Stress Testing
![Solvency](screenshots/07_solvency_stress.png)

### Agricultural Insurance
![Crop Insurance](screenshots/09_crop_insurance.png)

### Monte Carlo Simulation
![Monte Carlo](screenshots/10_monte_carlo.png)

### AI Claims Anomaly Detection
![AI Analytics](screenshots/11_claims_anomaly_detection.png)

### Model Validation
![Validation](screenshots/12_validation_sources.png)

Educational research project using public financial disclosures and clearly labelled synthetic actuarial assumptions. Not a production underwriting or fraud detection system.
