from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import altair as alt
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq, GroqError

from analytics import (
    calculate_statistics,
    compare_symbols,
    load_and_validate_csv,
    summarize_for_prompt,
)

load_dotenv()

REQUIRED_COLUMNS = ("date", "symbol", "open", "high", "low", "close", "volume")
MODEL_NAME = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
PROMPT_DIR = Path(__file__).resolve().parent / "prompts"

st.set_page_config(
    page_title="Stock Trend Explorer",
    page_icon=":material/monitoring:",
    layout="wide",
)


def _read_secret(name: str) -> str | None:
    try:
        value = st.secrets.get(name)
    except (KeyError, FileNotFoundError):
        value = None
    return str(value).strip() if value else os.getenv(name)


@st.cache_resource
def _groq_client(api_key: str) -> Groq:
    return Groq(api_key=api_key)


def _load_prompt(name: str) -> str:
    path = PROMPT_DIR / name
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RuntimeError(f"Could not read prompt file {path.name}.") from exc


def _groq_json(
    api_key: str,
    prompt_name: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    prompt = _load_prompt(prompt_name)
    response = _groq_client(api_key).chat.completions.create(
        model=MODEL_NAME,
        temperature=0.1,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": pd.Series(payload).to_json()},
        ],
    )
    if not response.choices:
        raise RuntimeError("Groq returned no choices.")
    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("Groq returned an empty response.")

    import json

    parsed = json.loads(content)
    if not isinstance(parsed, dict):
        raise RuntimeError("Groq returned invalid JSON.")
    return parsed


def _is_advice_free(text: str) -> bool:
    forbidden = (
        "buy ",
        "sell ",
        "hold ",
        "buy.",
        "sell.",
        "hold.",
        "strong buy",
        "strong sell",
        "price target",
        "should invest",
        "recommend",
    )
    lowered = f" {text.lower()} "
    return not any(term in lowered for term in forbidden)


def _validate_narrative(payload: dict[str, Any], required_anchors: list[str]) -> str:
    narrative = payload.get("narrative")
    if not isinstance(narrative, str) or not narrative.strip():
        raise RuntimeError("The AI response did not contain a narrative.")
    if not _is_advice_free(narrative):
        raise RuntimeError("The AI response contained investment advice.")

    missing = [anchor for anchor in required_anchors if anchor not in narrative]
    if missing:
        raise RuntimeError(
            "The AI narrative did not reproduce the required pandas statistics."
        )
    return narrative.strip()


def _chart_frame(data: pd.DataFrame) -> pd.DataFrame:
    return data[
        ["date", "close", "moving_average_20", "daily_return_pct"]
    ].rename(columns={"close": "Close", "moving_average_20": "20-day average"})


st.title("Stock Trend Explorer")
st.caption("Explore market data with pandas statistics and a Groq-assisted narrative.")
st.warning(
    "**For learning only, not investment advice.** "
    "This app does not recommend buying, selling, or holding any security."
)

uploaded = st.file_uploader(
    "Upload a stock-price CSV",
    type="csv",
    help="Required columns: date, symbol, open, high, low, close, volume.",
    max_upload_size=10,
)

if uploaded is None:
    sample_path = Path(__file__).resolve().parent / "data" / "stock_prices.csv"
    if sample_path.exists():
        source = sample_path
        source_label = "sample CSV"
    else:
        st.info("Upload a CSV to begin.")
        st.stop()
else:
    source = uploaded
    source_label = uploaded.name

try:
    raw = load_and_validate_csv(source)
except (OSError, UnicodeDecodeError, ValueError) as exc:
    st.error(f"Could not use {source_label}: {exc}")
    st.stop()

st.success(f"Loaded {len(raw):,} rows from {source_label}.")
st.dataframe(raw, hide_index=True, alt="Uploaded stock-price rows")

symbols = sorted(raw["symbol"].unique())
min_date = raw["date"].min().date()
max_date = raw["date"].max().date()

with st.sidebar:
    st.header("Analysis controls")
    selected_symbol = st.selectbox("Primary symbol", symbols)
    compare_symbol = st.selectbox(
        "Comparison symbol",
        [symbol for symbol in symbols if symbol != selected_symbol],
        index=0 if len(symbols) > 1 else None,
    )
    date_range = st.date_input(
        "Date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="date_range",
    )

if not isinstance(date_range, tuple) or len(date_range) != 2:
    st.info("Choose both a start and end date.")
    st.stop()

start_date, end_date = date_range
if start_date > end_date:
    st.error("The start date must be on or before the end date.")
    st.stop()

selected = raw[
    (raw["symbol"] == selected_symbol)
    & (raw["date"].dt.date >= start_date)
    & (raw["date"].dt.date <= end_date)
].copy()

if selected.empty:
    st.warning("No trading days exist for this symbol in the selected range.")
    st.stop()

stats = calculate_statistics(selected)
prompt_stats = summarize_for_prompt(stats)

st.subheader(f"{selected_symbol} overview")
metric_cols = st.columns(4)
metric_cols[0].metric("Trading days", f"{stats['trading_days']:,}")
metric_cols[1].metric("Period return", f"{stats['period_return_pct']:.2f}%")
metric_cols[2].metric(
    "Annualized volatility", f"{stats['annualized_volatility_pct']:.2f}%"
)
metric_cols[3].metric("Average volume", f"{stats['average_volume']:,.0f}")

chart_data = _chart_frame(stats["data"])
chart = (
    alt.Chart(chart_data)
    .transform_fold(
        ["Close", "20-day average"],
        as_=["Series", "Price"],
    )
    .mark_line(point=False)
    .encode(
        x=alt.X("date:T", title="Date"),
        y=alt.Y("Price:Q", title="Price"),
        color=alt.Color("Series:N", title="Series"),
        tooltip=[
            alt.Tooltip("date:T", title="Date"),
            alt.Tooltip("Series:N"),
            alt.Tooltip("Price:Q", format="$.2f"),
        ],
    )
    .properties(title=f"{selected_symbol} close and 20-day moving average")
)
st.altair_chart(chart, alt=f"{selected_symbol} closing price and 20-day moving average")

st.subheader("Pandas statistics")
stats_table = pd.DataFrame(
    [
        ("Trading days", str(stats["trading_days"])),
        ("Start close", f"${stats['start_close']:.2f}"),
        ("End close", f"${stats['end_close']:.2f}"),
        ("Period return", f"{stats['period_return_pct']:.2f}%"),
        (
            "Annualized volatility",
            f"{stats['annualized_volatility_pct']:.2f}%",
        ),
        ("Average volume", f"{stats['average_volume']:,.0f}"),
        (
            "Largest gain",
            f"{stats['largest_gain_pct']:.2f}%"
            if stats["largest_gain_pct"] is not None
            else "N/A",
        ),
        (
            "Largest drop",
            f"{stats['largest_drop_pct']:.2f}%"
            if stats["largest_drop_pct"] is not None
            else "N/A",
        ),
    ],
    columns=["Statistic", "Value"],
)
st.table(stats_table, alt="Pandas statistics for the selected symbol")

if stats["split_warning"]:
    st.warning(
        "A daily drop of 30% or more was detected. It may be a stock split, "
        "a data issue, or a severe market move; the return is not adjusted."
    )

st.subheader("Biggest daily moves")
move_table = stats["biggest_moves"].copy()
move_table["daily_return_pct"] = move_table["daily_return_pct"].map(
    lambda value: f"{value:.2f}%"
)
st.dataframe(
    move_table[["date", "close", "daily_return_pct"]],
    hide_index=True,
    alt="Largest absolute daily returns",
)

api_key = _read_secret("GROQ_API_KEY")
if not api_key:
    st.info("Set GROQ_API_KEY in Streamlit Secrets or .env to generate AI narratives.")
else:
    if st.button("Generate trend narrative", icon=":material/auto_awesome:", type="primary"):
        try:
            payload = _groq_json(
                api_key,
                "trend_narrative.txt",
                {"symbol": selected_symbol, "statistics": prompt_stats},
            )
            anchors = [
                f"{stats['period_return_pct']:.2f}%",
                f"{stats['annualized_volatility_pct']:.2f}%",
                f"{stats['trading_days']:,}",
            ]
            narrative = _validate_narrative(payload, anchors)
            st.markdown(narrative)
        except (GroqError, RuntimeError, ValueError) as exc:
            st.error(f"AI narrative unavailable: {exc}")

    if st.button("Explain moving average and volatility"):
        try:
            payload = _groq_json(
                api_key,
                "technical_terms.txt",
                {
                    "symbol": selected_symbol,
                    "moving_average": f"{stats['latest_moving_average']:.2f}",
                    "volatility": f"{stats['annualized_volatility_pct']:.2f}%",
                },
            )
            explanation = payload.get("explanation")
            if not isinstance(explanation, str) or not explanation.strip():
                raise RuntimeError("The AI response did not contain an explanation.")
            if not _is_advice_free(explanation):
                raise RuntimeError("The AI response contained investment advice.")
            st.markdown(explanation.strip())
        except (GroqError, RuntimeError, ValueError) as exc:
            st.error(f"Term explanation unavailable: {exc}")

if compare_symbol:
    comparison = raw[
        (raw["symbol"].isin([selected_symbol, compare_symbol]))
        & (raw["date"].dt.date >= start_date)
        & (raw["date"].dt.date <= end_date)
    ]
    comparison_stats = compare_symbols(comparison, [selected_symbol, compare_symbol])
    st.subheader("Symbol comparison")
    st.dataframe(
        comparison_stats,
        hide_index=True,
        alt="Comparison of selected symbols over the same period",
    )

    if api_key and st.button(
        "Generate comparison narrative", icon=":material/compare_arrows:"
    ):
        try:
            payload = _groq_json(
                api_key,
                "comparison.txt",
                {
                    "period": [str(start_date), str(end_date)],
                    "statistics": comparison_stats.to_dict(orient="records"),
                },
            )
            anchors = [
                f"{comparison_stats.loc[0, 'period_return_pct']:.2f}%",
                f"{comparison_stats.loc[1, 'period_return_pct']:.2f}%",
            ]
            narrative = _validate_narrative(payload, anchors)
            st.markdown(narrative)
        except (GroqError, RuntimeError, ValueError, KeyError) as exc:
            st.error(f"AI comparison unavailable: {exc}")
