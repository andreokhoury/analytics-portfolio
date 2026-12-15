"""Original source transformations adapted to accept local TWBX paths. Raw files are deliberately excluded."""
from collections import Counter, defaultdict
import csv
from datetime import date
import io
from zipfile import ZipFile


def zillow(path):

    with ZipFile(path) as package:
        member = next(n for n in package.namelist() if "/Metro_zhvi_" in n and n.endswith(".csv"))
        with io.TextIOWrapper(package.open(member), encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            dates = [f for f in reader.fieldnames if f[:4].isdigit()]
            raw = list(reader)
    latest, prior = dates[-1], dates[-13]
    top = sorted((r for r in raw if r["RegionType"] == "msa"), key=lambda r: int(r["SizeRank"]))[:10]
    nation = next(r for r in raw if r["RegionType"] == "country")
    metro_count = sum(r["RegionType"] == "msa" for r in raw)
    assert metro_count == 894 and latest == "2024-02-29"
    rows = []
    for raw_row in [nation, *top]:
        for as_of in dates:
            if not raw_row[as_of] or not (as_of.endswith("-12-31") or as_of == latest):
                continue
            idx = dates.index(as_of)
            last_value = raw_row[dates[idx - 12]] if idx >= 12 else ""
            value = float(raw_row[as_of])
            rows.append(dict(
                market=raw_row["RegionName"], as_of=as_of, year=as_of[:4], value=value,
                growth=value / float(last_value) - 1 if last_value else None,
                snapshot="Latest metro" if as_of == latest and raw_row is not nation else
                         "Latest U.S." if as_of == latest else
                         "Recent U.S. December" if raw_row is nation and as_of[:4] >= "2012" else
                         "December U.S." if raw_row is nation else "December metro",
                kind="U.S." if raw_row is nation else "Metro",
            ))
    ranked = [r for r in rows if r["snapshot"] == "Latest metro"]
    assert len(ranked) == 10 and all(r["growth"] is not None for r in ranked)
    return rows


def campus(path):
    counts, minutes = Counter(), defaultdict(float)
    with ZipFile(path) as package:
        for q in (2, 3, 4):
            member = next(n for n in package.namelist() if n.endswith(f"/2023_cdr_q{q}.csv"))
            with io.TextIOWrapper(package.open(member), encoding="utf-8-sig", newline="") as handle:
                for row in csv.DictReader(handle):
                    month = row["_time"][:7]
                    month_number = date.fromisoformat(month + "-01").month
                    assert 1 + (month_number - 1) // 3 == q
                    group = row["dept"].strip()
                    key = month, group
                    count_minutes = float(row["duration_in_minutes"])
                    assert count_minutes > 0
                    counts[key] += 1
                    minutes[key] += count_minutes
    totals = Counter()
    for (_, group), count in counts.items():
        if group:
            totals[group] += count
    aliases = {name: f"Group {i}" for i, (name, _) in enumerate(totals.most_common(6), 1)}
    groups = defaultdict(Counter)
    for (month, dept), count in counts.items():
        group = "Unmapped" if not dept else aliases.get(dept, "Other mapped")
        groups[(month, group)]["records"] += count
        groups[(month, group)]["minutes"] += minutes[(month, dept)]
    rows = [
        dict(month=month, month_no=month[-2:], group=group, quarter=f"Q{1 + (int(month[-2:]) - 1) // 3}",
             records=int(n["records"]), minutes=round(n["minutes"], 4),
             unmapped=int(n["records"]) if group == "Unmapped" else 0)
        for (month, group), n in sorted(groups.items())
    ]
    total_records = sum(r["records"] for r in rows)
    unmapped_rate = sum(r["unmapped"] for r in rows) / total_records
    assert total_records == 2513790 and min(r["records"] for r in rows) >= 10
    assert abs(sum(r["minutes"] for r in rows) - sum(minutes.values())) < .01
    return rows
