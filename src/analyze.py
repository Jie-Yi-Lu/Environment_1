"""Analyze Taiwan air quality data and produce a PM2.5 plot."""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
HOUR_COLS = [f"{h:02d}" for h in range(24)]


def load_station(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]
    return df


def to_long(df: pd.DataFrame) -> pd.DataFrame:
    long = df.melt(
        id_vars=["測站", "日期", "測項"],
        value_vars=HOUR_COLS,
        var_name="hour",
        value_name="value",
    )
    long["日期"] = pd.to_datetime(long["日期"], errors="coerce")
    long["timestamp"] = long["日期"] + pd.to_timedelta(long["hour"].astype(int), unit="h")
    long["value"] = pd.to_numeric(long["value"], errors="coerce")
    return long


def main() -> None:
    files = sorted(RAW_DIR.glob("*_2025.csv"))
    print(f"Found {len(files)} station files")

    frames = []
    for f in files:
        try:
            df = load_station(f)
            long = to_long(df)
            pm25 = long[long["測項"] == "PM2.5"].dropna(subset=["value"])
            if not pm25.empty:
                frames.append(pm25)
        except Exception as e:
            print(f"  skip {f.name}: {e}")

    all_pm25 = pd.concat(frames, ignore_index=True)
    print(f"Total PM2.5 records: {len(all_pm25):,}")

    # Daily mean per station
    all_pm25["date"] = all_pm25["timestamp"].dt.date
    daily = all_pm25.groupby(["測站", "date"])["value"].mean().reset_index()

    # Top 10 most polluted stations (by mean PM2.5)
    station_means = (
        all_pm25.groupby("測站")["value"].mean().sort_values(ascending=False)
    )
    print("\nTop 10 stations by mean PM2.5 (μg/m³):")
    print(station_means.head(10).round(2))
    print("\nBottom 5 stations by mean PM2.5 (μg/m³):")
    print(station_means.tail(5).round(2))

    top_stations = station_means.head(6).index.tolist()

    # Plot: daily PM2.5 trend for top 6 stations
    fig, axes = plt.subplots(2, 1, figsize=(12, 9))

    ax1 = axes[0]
    for st in top_stations:
        sub = daily[daily["測站"] == st].sort_values("date")
        ax1.plot(sub["date"], sub["value"], label=st, linewidth=1.2, alpha=0.85)
    ax1.set_title("Daily Mean PM2.5 — Top 6 Most Polluted Stations (Taiwan, 2025)")
    ax1.set_ylabel("PM2.5 (μg/m³)")
    ax1.set_xlabel("Date")
    ax1.legend(loc="upper right", ncol=3, fontsize=9)
    ax1.grid(True, alpha=0.3)
    ax1.axhline(15, color="red", linestyle="--", alpha=0.5, label="WHO annual guideline (15)")

    # Bar chart: mean PM2.5 by station (top 20)
    ax2 = axes[1]
    top20 = station_means.head(20)
    colors = ["#d62728" if v > 35 else "#ff7f0e" if v > 15 else "#2ca02c" for v in top20.values]
    ax2.bar(range(len(top20)), top20.values, color=colors)
    ax2.set_xticks(range(len(top20)))
    ax2.set_xticklabels(top20.index, rotation=45, ha="right")
    ax2.set_title("Mean PM2.5 by Station — Top 20 (2025)")
    ax2.set_ylabel("PM2.5 (μg/m³)")
    ax2.axhline(15, color="green", linestyle="--", alpha=0.6, label="WHO guideline (15)")
    ax2.axhline(35, color="red", linestyle="--", alpha=0.6, label="Unhealthy (35)")
    ax2.legend()
    ax2.grid(True, alpha=0.3, axis="y")

    plt.tight_layout()
    out = REPORTS_DIR / "pm25_analysis.png"
    plt.savefig(out, dpi=120, bbox_inches="tight")
    print(f"\nSaved plot to {out}")


if __name__ == "__main__":
    main()
