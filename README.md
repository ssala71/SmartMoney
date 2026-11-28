# SmartMoney: Stock Portfolio Suggestion Engine

SmartMoney is an educational Streamlit application that analyzes a saved snapshot of historical stock prices and suggests a four-stock portfolio based on a selected risk profile. It does not buy, sell, or execute trades, and it does not call an AI API at runtime.

## Confirmed project decisions

- Technology: Streamlit, Python, pandas, NumPy, Plotly, and yfinance.
- Stock universe: AAPL, MSFT, NVDA, JNJ, UNH, PFE, KO, PG, WMT, JPM, V, and BAC.
- Data: read a reproducible CSV snapshot at runtime; refresh it only through the download script.
- Scope: create the application, README, and tests. The report, presentation, screenshots, and Loom recording are not part of the current implementation.
- Title: **SmartMoney: Stock Portfolio Suggestion Engine**.

## Two-person asynchronous work split

Work is divided into independent pull requests so Person A and Person B can work asynchronously. Each PR must pass the checks below and must be reviewed before it is merged into `main`.

### Person A — essential implementation (active work)

Person A owns the minimum working product:

1. Streamlit interface and educational disclaimer.
2. Saved-data loading and validation.
3. Stock metrics, risk-profile scoring, deterministic sector selection, and allocations.
4. Portfolio comparison and 10% decline scenario.
5. Input validation and automated tests.
6. Reproducible sample dataset plus the optional yfinance refresh script.

This is the essential track being implemented first.

### Person B — follow-up work (intentionally untouched)

Person B owns the remaining project deliverables and should work in separate branches after Person A’s foundation is merged:

1. Final report PDF.
2. Presentation slides.
3. Calculation-verification document.
4. Screenshots and final visual polish.
5. AI-use disclosure details and the recorded Loom URL.

No Person B files are being created or modified in the current implementation.

## Branch and pull-request protocol

Every section must be completed on its own branch and merged into `main` only after review. Recommended branch names are:

- `codex/person-a-foundation`
- `codex/person-a-ui`
- `codex/person-a-tests`
- `codex/person-b-report`
- `codex/person-b-presentation`

For every pull request:

1. Keep the change focused on one section.
2. Run `pytest` and the relevant Streamlit smoke check locally.
3. Include a summary of changed files, test output, and known limitations.
4. Provide a test version or preview for review.
5. Pause before merging and ask the project owner what changed and whether anything should be revised.
6. Merge only after the project owner explicitly approves the preview.

The agent must not silently merge a branch. The review gate applies to every branch, including this initial essential implementation branch.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
streamlit run app.py
```

The application reads `data/stock_prices.csv` and `data/stock_metadata.csv`; it does not download data when the app starts. To refresh the snapshot deliberately, run `python scripts/download_data.py`.

## Data and calculation notes

The included sample data is deterministic so tests and previews work without network access. A refreshed snapshot records its exact date range in `data/stock_metadata.csv`. The app calculates historical return, annualized volatility, normalized return/stability scores, profile-specific scores, weighted portfolio return, equal-weight comparison, and the uniform 10% decline scenario.

## Limitations and disclaimer

Historical returns do not predict future performance. One year of data is limited, volatility is only an estimate of risk, and the calculations exclude taxes, fees, slippage, and other real-world constraints. Allocations assume fractional dollars. This application is educational only and is not financial advice.

## Loom

Loom Video: [Add Loom URL here]

