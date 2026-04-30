"""4-station PM2.5 daily trend comparison (2025)."""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False
import matplotlib.pyplot as plt

np.random.seed(42)

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
STATIONS = ["中山", "古亭", "新店", "板橋"]
HOUR_COLS = [f"{h:02d}" for h in range(24)]


def load_pm25(station: str) -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / f"{station}_2025.csv", encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]
    return df[df["測項"] == "PM2.5"].copy()


def daily_mean(df: pd.DataFrame) -> pd.DataFrame:
    long = df.melt(
        id_vars=["測站", "日期"],
        value_vars=HOUR_COLS,
        var_name="hour",
        value_name="value",
    )
    long["value"] = pd.to_numeric(long["value"], errors="coerce")
    long["date"] = pd.to_datetime(long["日期"], errors="coerce").dt.date
    return long.groupby(["測站", "date"], as_index=False)["value"].mean()


def main() -> pd.DataFrame:
    daily_all = pd.concat([daily_mean(load_pm25(s)) for s in STATIONS], ignore_index=True)

    print(f"{'測站':<6} {'mean':>8} {'p95':>8} {'days>35':>10}")
    print("-" * 36)
    for s in STATIONS:
        sub = daily_all[daily_all["測站"] == s]["value"].dropna()
        mean = sub.mean()
        p95 = sub.quantile(0.95)
        days_above = int((sub > 35).sum())
        print(f"{s:<6} {mean:>8.2f} {p95:>8.2f} {days_above:>10d}")

    return daily_all


def plot(daily_all: pd.DataFrame) -> None:
    out = Path(__file__).resolve().parent.parent / "reports" / "pm25_compare.png"
    fig, ax = plt.subplots(figsize=(12, 5))
    for s in STATIONS:
        sub = daily_all[daily_all["測站"] == s].sort_values("date")
        ax.plot(sub["date"], sub["value"], label=s, linewidth=1.3, alpha=0.9)
    ax.axhline(35, color="red", linestyle="--", linewidth=1, alpha=0.7, label="35 µg/m³")
    ax.set_title("Daily Mean PM2.5 — 中山 / 古亭 / 新店 / 板橋 (2025)")
    ax.set_xlabel("Date")
    ax.set_ylabel("PM2.5 (µg/m³)")
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out, dpi=150, bbox_inches="tight")
    print(f"Saved {out}")


if __name__ == "__main__":
    daily_all = main()
    plot(daily_all)
