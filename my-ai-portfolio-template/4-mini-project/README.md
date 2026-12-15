# Stock Trend Explorer

A Streamlit app that validates stock-price CSV files, calculates descriptive
statistics with pandas, compares symbols, plots closing prices with a 20-day
moving average, and uses Groq only to narrate the already-computed results.

> **For learning only, not investment advice.** The app does not recommend
> buying, selling, or holding any security.

## Live app

Deployment URL: **Pending Streamlit Community Cloud deployment.** Add the public
URL here after deploying this repository.

## Dataset and problem

The bundled [sample CSV](data/stock_prices.csv) contains 300 rows for three
synthetic symbols (`ALPH`, `BETA`, and `GAMM`) across 100 trading days. It is
designed to demonstrate return, moving-average, volatility, comparison, and
split-warning behavior without using real personal or confidential data.

The app accepts a CSV with these required columns:

```text
date,symbol,open,high,low,close,volume
```

The app rejects empty files, malformed dates or numbers, invalid OHLC rows,
negative volume, duplicate date-symbol rows, and missing required columns.

## Run locally

1. Create and activate a Python 3.11+ environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and add your own Groq API key:

   ```text
   GROQ_API_KEY=your_groq_api_key_here
   ```

4. Start the app:

   ```bash
   streamlit run app.py
   ```

The app loads the bundled sample automatically when no file is uploaded.

## Streamlit Community Cloud

1. Push this repository to GitHub.
2. Create a Streamlit Community Cloud app with `app.py` as the entry point.
3. In **App settings > Secrets**, add:

   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   GROQ_MODEL = "llama-3.3-70b-versatile"
   ```

4. Deploy and add the resulting URL to the Live app section above.

The key is read only from `st.secrets` or `.env`; it is never hardcoded or
committed.

## AI workflow and prompts

The app uses Groq's `llama-3.3-70b-versatile` model by default. The model can be
changed with `GROQ_MODEL`.

1. pandas validates the CSV and computes every statistic.
2. The app sends only the selected symbol's compact statistic object or the two
   symbols' compact comparison rows to Groq.
3. Groq receives one of the prompt files in [prompts/](prompts/):
   - [trend_narrative.txt](prompts/trend_narrative.txt)
   - [technical_terms.txt](prompts/technical_terms.txt)
   - [comparison.txt](prompts/comparison.txt)
4. The app requires JSON output, checks required numeric anchors against the
   pandas table, rejects investment-advice language, and shows a clear error
   for empty, malformed, or unavailable responses.

No complete CSV or raw row list is placed in an LLM prompt.

## Statistics

- Daily return: close-to-close percentage change.
- 20-day moving average: rolling mean with a minimum of one observation.
- Volatility: sample standard deviation of daily returns multiplied by
  `sqrt(252)`, annualized.
- Period return: first close to last close.
- Biggest moves: the five largest absolute daily returns.
- Split warning: a daily drop of 30% or more, which may represent a stock split,
  data issue, or severe move.

All counts, totals, averages, filters, comparisons, and chart values are
computed with pandas. The LLM does not perform arithmetic.

## Testing and responsible AI

Run the tests:

```bash
pytest -q
```

The [test log](test-log.md) records 14 scenarios, including a date range with no
trading days and a sudden 50% drop. It also records one prompt change and an
honest re-test result.

Responsible-AI checks:

- The UI displays a persistent learning-only, not-investment-advice notice.
- The prompt forbids buying, selling, holding, recommendations, and price
  targets.
- The app rejects model output containing advice phrases.
- Narrative values are checked against the pandas statistics table.
- API errors, empty results, invalid JSON, and invalid AI output are surfaced
  in the UI.
- No real personal or confidential data is included in the repository.
- The app sends only compact, task-relevant statistics.

## Project files

- [app.py](app.py): Streamlit interface and Groq integration.
- [analytics.py](analytics.py): CSV validation and pandas calculations.
- [requirements.txt](requirements.txt): deployment dependencies.
- [data/stock_prices.csv](data/stock_prices.csv): synthetic sample data.
- [prompts/](prompts/): all LLM prompt templates.
- [.env.example](.env.example): safe configuration template.
- [test_analytics.py](test_analytics.py) and [test_app.py](test_app.py): tests.
