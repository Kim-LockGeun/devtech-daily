"""Export only aggregate GA4 visitor counts; never save the OAuth token."""
import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

PROPERTY = "570791460"
START = "2026-12-18"
KST = dt.timezone(dt.timedelta(hours=9))
TARGET = Path(__file__).resolve().parents[1] / "public/visitor-stats.json"

def count(token, start, end):
    body = {"dateRanges": [{"startDate": start, "endDate": end}],
            "metrics": [{"name": "totalUsers"}]}
    req = Request(
        f"https://analyticsdata.googleapis.com/v1beta/properties/{PROPERTY}:runReport",
        data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urlopen(req, timeout=30) as response:
        data = json.load(response)
    metadata = data.get("metadata", {})
    if metadata.get("subjectToThresholding") or metadata.get("samplingMetadatas") or metadata.get("dataLossFromOtherRow") or metadata.get("dataTruncationReasons") or metadata.get("emptyReason"):
        raise ValueError("Incomplete analytics data")
    if metadata.get("timeZone") != "Asia/Seoul":
        raise ValueError("Unexpected report timezone")
    rows = data.get("rows", [])
    metric_names = [header.get("name") for header in data.get("metricHeaders", [])]
    if metric_names != ["totalUsers"] and (rows or metric_names):
        raise ValueError("Unexpected metric")
    if not rows:
        if data.get("rowCount", 0) != 0:
            raise ValueError("Missing report rows")
        return 0
    if len(rows) != 1:
        raise ValueError("Unexpected report rows")
    value = int(rows[0]["metricValues"][0]["value"])
    if value < 0:
        raise ValueError("Negative count")
    return value

def export(token, target=TARGET, now=None):
    now = now or dt.datetime.now(KST)
    today = now.date().isoformat()
    total = count(token, START, today)
    if total == 0:
        raise ValueError("No measured users yet")
    daily = count(token, today, today)
    if daily > total:
        raise ValueError("Inconsistent report")
    value = {"date": today, "since": START, "today": daily, "total": total,
             "updated": now.isoformat(timespec="seconds")}
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(target)

if __name__ == "__main__":
    export(os.environ["GA_ACCESS_TOKEN"])
