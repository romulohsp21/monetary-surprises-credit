"""Download and cache the raw open data used in the project.

Sources (all public, no login):
  * BCB SGS time-series API (credit, Selic target, IPCA, IBC-Br)
  * BCB Olinda OData, Focus survey: per-meeting Selic expectations
  * BCB website API: history of Copom meetings and decisions

Raw responses are cached as JSON in data/raw/ (git-ignored). Delete that folder
to force a fresh download.
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timedelta

import pandas as pd
import requests

from .config import (COPOM_HISTORY_URL, FETCH_END, FETCH_START, FOCUS_URL, RAW,
                     SGS_SERIES, SGS_URL)

HEADERS = {"User-Agent": "research-replication-script/1.0", "Accept": "application/json"}


def _get_json(url: str, params: dict | None = None, tries: int = 5):
    last = None
    for k in range(tries):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=120)
            if r.status_code == 200:
                return r.json()
            last = f"HTTP {r.status_code}: {r.text[:200]}"
        except (requests.RequestException, ValueError) as e:  # network or JSON
            last = repr(e)
        time.sleep(2 * (k + 1))
    raise RuntimeError(f"Failed to download {url} ({params}): {last}")


# ----------------------------------------------------------------------------- SGS
def _date_windows(start: str, end: str, years: int = 9):
    """Split [start, end] (dd/mm/yyyy) into windows shorter than 10 years
    (the SGS API rejects longer ranges for daily series)."""
    s = datetime.strptime(start, "%d/%m/%Y")
    e = datetime.strptime(end, "%d/%m/%Y")
    while s <= e:
        w_end = min(datetime(s.year + years, s.month, s.day) - timedelta(days=1), e)
        yield s.strftime("%d/%m/%Y"), w_end.strftime("%d/%m/%Y")
        s = w_end + timedelta(days=1)


def fetch_sgs(code: int, start: str = FETCH_START, end: str = FETCH_END,
              refresh: bool = False) -> pd.DataFrame:
    path = RAW / f"sgs_{code}.json"
    if path.exists() and not refresh:
        rows = json.loads(path.read_text(encoding="utf-8"))
    else:
        rows = []
        for a, b in _date_windows(start, end):
            part = _get_json(SGS_URL.format(code=code),
                             {"formato": "json", "dataInicial": a, "dataFinal": b})
            rows.extend(part)
        RAW.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rows), encoding="utf-8")
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["value"] = pd.to_numeric(df["valor"], errors="coerce")
    return df[["date", "value"]].drop_duplicates("date").sort_values("date").reset_index(drop=True)


def fetch_all_sgs(refresh: bool = False) -> dict[str, pd.DataFrame]:
    out = {}
    for code, (name, _title) in SGS_SERIES.items():
        out[name] = fetch_sgs(code, refresh=refresh)
    return out


# ----------------------------------------------------------------------------- Copom
def fetch_copom_meetings(refresh: bool = False) -> pd.DataFrame:
    """All Copom meetings with the decided Selic target (one row per meeting)."""
    path = RAW / "copom_historicotaxasjuros.json"
    if path.exists() and not refresh:
        payload = json.loads(path.read_text(encoding="utf-8"))
    else:
        payload = _get_json(COPOM_HISTORY_URL)
        RAW.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload), encoding="utf-8")
    d = pd.DataFrame(payload["conteudo"])
    # timestamps are midnight Brasilia time expressed in UTC
    d["decision_date"] = (pd.to_datetime(d["DataReuniaoCopom"], utc=True)
                          .dt.tz_convert("America/Sao_Paulo").dt.tz_localize(None).dt.normalize())
    d = d.rename(columns={"NumeroReuniaoCopom": "meeting", "MetaSelic": "target",
                          "ReuniaoExtraordinaria": "extraordinary"})
    d["meeting"] = d["meeting"].astype(int)
    d = d[["meeting", "decision_date", "target", "extraordinary"]]
    return d.sort_values("decision_date").reset_index(drop=True)


# ----------------------------------------------------------------------------- Focus
def fetch_focus_selic(start_date: str = "2010-06-01", refresh: bool = False) -> pd.DataFrame:
    """Focus survey, per-meeting Selic expectations (both calculation bases).

    baseCalculo 0 = all forecasts submitted in the last 30 days (the standard
    published statistic); baseCalculo 1 = forecasts updated in the last 5 business days.
    """
    path = RAW / "focus_selic_meetings.json"
    if path.exists() and not refresh:
        rows = json.loads(path.read_text(encoding="utf-8"))
    else:
        rows, skip, top = [], 0, 20000
        while True:
            # build the query by hand: OData needs %20, not '+', for spaces
            q = (f"?$format=json&$top={top}&$skip={skip}&$orderby=Data%20asc,Reuniao%20asc,baseCalculo%20asc"
                 f"&$filter=Data%20ge%20'{start_date}'")
            part = _get_json(FOCUS_URL + q)["value"]
            rows.extend(part)
            if len(part) < top:
                break
            skip += top
        RAW.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rows), encoding="utf-8")
    df = pd.DataFrame(rows)
    df["Data"] = pd.to_datetime(df["Data"])
    return df


def download_all(refresh: bool = False) -> None:
    fetch_all_sgs(refresh)
    fetch_copom_meetings(refresh)
    fetch_focus_selic(refresh=refresh)
    stamp = RAW / "ACCESS_DATE.txt"
    if refresh or not stamp.exists():
        stamp.write_text(f"Raw data downloaded on {datetime.now():%Y-%m-%d %H:%M}\n",
                         encoding="utf-8")


if __name__ == "__main__":
    download_all()
