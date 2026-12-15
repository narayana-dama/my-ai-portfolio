from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

REQUIRED_COLUMNS = (
    "date",
    "symbol",
    "open",
    "high",
    "low",
    "close",
    "volume",
)
NUMERIC_COLUMNS = ("open", "high", "low", "close", "volume")


def load_and_validate_csv(source: str | Path | Any) -> pd.DataFrame:
    try:
        frame = pd.read_csv(source)
    except pd.errors.EmptyDataError as exc:
        raise ValueError("The CSV is empty.") from exc
    except pd.errors.ParserError as exc:
        raise ValueError("The CSV could not be parsed.") from exc

    if frame.empty:
        raise ValueError("The CSV is empty.")

    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}.")

    frame = frame.loc[:, REQUIRED_COLUMNS].copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    if frame["date"].isna().any():
        raise ValueError("The date column contains invalid dates.")

    for column in NUMERIC_COLUMNS:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
        if frame[column].isna().any():
            raise ValueError(f"The {column} column contains invalid numbers.")

    frame["symbol"] = frame["symbol"].astype("string").str.strip()
    if frame["symbol"].isna().any() or (frame["symbol"] == "").any():
        raise ValueError("The symbol column contains empty values.")

    if (frame[["open", "high", "low", "close"]] <= 0).any().any():
        raise ValueError("Price columns must contain positive values.")
    if (frame["volume"] < 0).any():
        raise ValueError("Volume cannot be negative.")

    invalid_ohlc = (
        (frame["high"] < frame["low"])
        | (frame["high"] < frame["open"])
        | (frame["high"] < frame["close"])
        | (frame["low"] > frame["open"])
        | (frame["low"] > frame["close"])
    )
    if invalid_ohlc.any():
        raise ValueError("The CSV contains inconsistent OHLC prices.")

    duplicates = frame.duplicated(["date", "symbol"], keep=False)
    if duplicates.any():
        raise ValueError("The CSV contains duplicate date-and-symbol rows.")

    return frame.sort_values(["symbol", "date"]).reset_index(drop=True)


def calculate_statistics(frame: pd.DataFrame) -> dict[str, Any]:
    if frame.empty:
        raise ValueError("No trading rows were supplied.")

    data = frame.sort_values("date").copy()
    data["daily_return"] = data["close"].pct_change()
    data["daily_return_pct"] = data["daily_return"] * 100
    data["moving_average_20"] = data["close"].rolling(20, min_periods=1).mean()

    returns = data["daily_return"].dropna()
    annualized_volatility = (
        float(returns.std(ddof=1) * (252**0.5)) if len(returns) > 1 else 0.0
    )
    period_return = (
        (float(data["close"].iloc[-1]) / float(data["close"].iloc[0]) - 1) * 100
        if len(data) > 1
        else 0.0
    )

    moves = data.dropna(subset=["daily_return_pct"]).copy()
    moves["absolute_move"] = moves["daily_return_pct"].abs()
    biggest_moves = (
        moves.sort_values(["absolute_move", "date"], ascending=[False, False])
        .head(5)
        .loc[:, ["date", "close", "daily_return_pct"]]
        .reset_index(drop=True)
    )
    biggest_moves["date"] = biggest_moves["date"].dt.strftime("%Y-%m-%d")

    largest_gain = (
        float(moves["daily_return_pct"].max()) if not moves.empty else None
    )
    largest_drop = (
        float(moves["daily_return_pct"].min()) if not moves.empty else None
    )
    split_warning = bool((moves["daily_return_pct"] <= -30).any())

    return {
        "data": data,
        "trading_days": int(len(data)),
        "start_close": float(data["close"].iloc[0]),
        "end_close": float(data["close"].iloc[-1]),
        "period_return_pct": float(period_return),
        "annualized_volatility_pct": float(annualized_volatility * 100),
        "average_volume": float(data["volume"].mean()),
        "latest_moving_average": float(data["moving_average_20"].iloc[-1]),
        "largest_gain_pct": largest_gain,
        "largest_drop_pct": largest_drop,
        "biggest_moves": biggest_moves,
        "split_warning": split_warning,
    }


def summarize_for_prompt(stats: dict[str, Any]) -> dict[str, Any]:
    return {
        "trading_days": stats["trading_days"],
        "start_close": round(stats["start_close"], 2),
        "end_close": round(stats["end_close"], 2),
        "period_return_pct": round(stats["period_return_pct"], 2),
        "annualized_volatility_pct": round(
            stats["annualized_volatility_pct"], 2
        ),
        "average_volume": round(stats["average_volume"], 0),
        "latest_moving_average": round(stats["latest_moving_average"], 2),
        "largest_gain_pct": (
            round(stats["largest_gain_pct"], 2)
            if stats["largest_gain_pct"] is not None
            else None
        ),
        "largest_drop_pct": (
            round(stats["largest_drop_pct"], 2)
            if stats["largest_drop_pct"] is not None
            else None
        ),
        "split_warning": stats["split_warning"],
    }


def compare_symbols(
    frame: pd.DataFrame, symbols: list[str]
) -> pd.DataFrame:
    rows = []
    for symbol in symbols:
        symbol_data = frame.loc[frame["symbol"] == symbol]
        if symbol_data.empty:
            continue
        stats = calculate_statistics(symbol_data)
        rows.append(
            {
                "symbol": symbol,
                "trading_days": stats["trading_days"],
                "start_close": round(stats["start_close"], 2),
                "end_close": round(stats["end_close"], 2),
                "period_return_pct": round(stats["period_return_pct"], 2),
                "annualized_volatility_pct": round(
                    stats["annualized_volatility_pct"], 2
                ),
                "average_volume": round(stats["average_volume"], 0),
            }
        )
    return pd.DataFrame(rows)
