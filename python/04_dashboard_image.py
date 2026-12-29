"""Create a dark, data-driven Netflix catalog dashboard image."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyBboxPatch
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUTPUT = ROOT / "images" / "dashboard.png"

BACKGROUND = "#0B0B0F"
PANEL = "#18181F"
TEXT = "#F5F5F5"
MUTED = "#A6A6B0"
GRID = "#34343D"
RED = "#E50914"
ACCENTS = ["#E50914", "#E6B422", "#31A7A5", "#7B61A8", "#4C8EDA", "#EF7B45"]


def style_panel(ax, title):
    ax.set_facecolor(PANEL)
    ax.set_title(title, loc="left", color=TEXT, fontsize=12, fontweight="bold", pad=10)
    ax.tick_params(colors=MUTED, labelsize=8)
    for spine in ax.spines.values():
        spine.set_visible(False)


def main():
    titles = pd.read_csv(DATA / "titles.csv")
    genres = pd.read_csv(DATA / "title_genre.csv")
    countries = pd.read_csv(DATA / "title_country.csv")
    unique_titles = titles.drop_duplicates("show_id").copy()

    type_counts = unique_titles.groupby("type")["show_id"].nunique()
    total_titles = int(unique_titles["show_id"].nunique())
    movies = int(type_counts.get("Movie", 0))
    tv_shows = int(type_counts.get("TV Show", 0))
    country_count = int(countries["country"].dropna().nunique())

    unique_titles["year_added"] = pd.to_numeric(
        unique_titles["year_added"], errors="coerce"
    )
    years = list(range(2016, 2022))
    yearly = (
        unique_titles.dropna(subset=["year_added"])
        .assign(year_added=lambda frame: frame["year_added"].astype(int))
        .groupby(["year_added", "type"])["show_id"]
        .nunique()
        .unstack(fill_value=0)
        .reindex(index=years, columns=["Movie", "TV Show"], fill_value=0)
    )

    audience = (
        unique_titles.assign(audience=unique_titles["audience"].fillna("Unknown"))
        .groupby("audience")["show_id"]
        .nunique()
        .sort_values(ascending=False)
    )
    genre_counts = (
        genres.dropna(subset=["genre"])
        .drop_duplicates(["show_id", "genre"])["genre"]
        .value_counts()
        .head(8)
    )
    country_counts = (
        countries.dropna(subset=["country"])
        .drop_duplicates(["show_id", "country"])["country"]
        .value_counts()
        .head(8)
    )

    peak_year = int(yearly.sum(axis=1).idxmax())
    peak_additions = int(yearly.loc[peak_year].sum())
    top_genre, top_genre_count = genre_counts.index[0], int(genre_counts.iloc[0])
    top_country, top_country_count = country_counts.index[0], int(country_counts.iloc[0])
    movie_share = 100 * movies / total_titles if total_titles else 0

    fig = plt.figure(figsize=(16, 9), facecolor=BACKGROUND)
    fig.text(
        0.05, 0.965, "NETFLIX  /  CONTENT INSIGHTS",
        color=RED, fontsize=11, fontweight="bold", va="top",
    )
    fig.text(
        0.05, 0.925, "A catalog snapshot, built from the data",
        color=TEXT, fontsize=19, fontweight="bold", va="top",
    )
    grid = GridSpec(
        4, 12, figure=fig,
        height_ratios=[0.95, 3.5, 2.8, 0.95],
        left=0.075, right=0.95, bottom=0.055, top=0.88,
        hspace=0.38, wspace=0.42,
    )

    kpis = [
        ("TOTAL TITLES", total_titles),
        ("MOVIES", movies),
        ("TV SHOWS", tv_shows),
        ("COUNTRIES", country_count),
    ]
    for index, (label, value) in enumerate(kpis):
        ax = fig.add_subplot(grid[0, index * 3:(index + 1) * 3])
        ax.set_axis_off()
        ax.add_patch(FancyBboxPatch(
            (0.01, 0.04), 0.98, 0.92,
            boxstyle="round,pad=0.012,rounding_size=0.04",
            transform=ax.transAxes, facecolor=PANEL, edgecolor=PANEL,
        ))
        ax.text(0.07, 0.68, label, transform=ax.transAxes,
                color=MUTED, fontsize=8, fontweight="bold", va="center")
        ax.text(0.07, 0.30, f"{value:,}", transform=ax.transAxes,
                color=TEXT, fontsize=21, fontweight="bold", va="center")

    line_ax = fig.add_subplot(grid[1, :7])
    style_panel(line_ax, "Titles added per year  ·  2021 is partial")
    for title_type, color in (("Movie", RED), ("TV Show", "#E6B422")):
        line_ax.plot(
            years, yearly[title_type], label=title_type,
            color=color, marker="o", linewidth=2.3, markersize=5,
        )
    line_ax.set_xticks(years)
    line_ax.set_ylabel("Titles", color=MUTED, fontsize=8)
    line_ax.grid(axis="y", color=GRID, linewidth=0.7)
    line_ax.set_axisbelow(True)
    line_ax.legend(
        frameon=False, labelcolor=TEXT, fontsize=8, ncol=2,
        loc="upper left",
    )

    audience_ax = fig.add_subplot(grid[1, 7:])
    style_panel(audience_ax, "Audience mix")
    audience_ax.set_axis_off()
    pie_ax = audience_ax.inset_axes([0.00, 0.02, 0.57, 0.90])
    wedges, _, _ = pie_ax.pie(
        audience.values,
        colors=ACCENTS[:len(audience)],
        startangle=90,
        counterclock=False,
        autopct=lambda pct: f"{pct:.0f}%" if pct >= 5 else "",
        pctdistance=0.78,
        textprops={"color": TEXT, "fontsize": 8, "fontweight": "bold"},
        wedgeprops={"width": 0.38, "edgecolor": PANEL, "linewidth": 2},
    )
    pie_ax.set_facecolor(PANEL)
    audience_labels = [
        f"{name}  ·  {int(count):,}" for name, count in audience.items()
    ]
    audience_ax.legend(
        wedges, audience_labels, frameon=False, labelcolor=TEXT,
        fontsize=8, loc="center left", bbox_to_anchor=(0.58, 0.48),
        handlelength=1.0, handletextpad=0.6, borderaxespad=0,
    )

    bottom_charts = (
        (fig.add_subplot(grid[2, 1:6]), genre_counts, "Top 8 genres"),
        (fig.add_subplot(grid[2, 7:]), country_counts, "Top 8 countries"),
    )
    for ax, counts, title in bottom_charts:
        position = ax.get_position()
        ax.set_position([
            position.x0, position.y0 - 0.02,
            position.width, position.height,
        ])
        style_panel(ax, title)
        ordered = counts.sort_values(ascending=True)
        bars = ax.barh(ordered.index, ordered.values, color=RED, height=0.66)
        ax.bar_label(bars, labels=[f"{int(v):,}" for v in ordered.values],
                     padding=4, color=TEXT, fontsize=8)
        ax.set_xlim(0, max(ordered.values) * 1.18)
        ax.grid(axis="x", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", colors=TEXT, labelsize=8, length=0)
        ax.tick_params(axis="x", colors=MUTED, labelsize=7)

    insights = [
        ("CATALOG MIX", f"{movie_share:.1f}% movies"),
        ("PEAK YEAR · 2016–2021", f"{peak_year}  ·  {peak_additions:,} titles"),
        ("TOP GENRE", f"{top_genre}  ·  {top_genre_count:,} titles"),
        ("TOP COUNTRY", f"{top_country}  ·  {top_country_count:,} titles"),
    ]
    for index, (label, value) in enumerate(insights):
        ax = fig.add_subplot(grid[3, index * 3:(index + 1) * 3])
        ax.set_axis_off()
        ax.add_patch(FancyBboxPatch(
            (0.01, 0.04), 0.98, 0.92,
            boxstyle="round,pad=0.012,rounding_size=0.04",
            transform=ax.transAxes, facecolor=PANEL, edgecolor=PANEL,
        ))
        ax.text(0.06, 0.67, label, transform=ax.transAxes,
                color=MUTED, fontsize=7, fontweight="bold", va="center")
        ax.text(0.06, 0.30, value, transform=ax.transAxes,
                color=TEXT, fontsize=9, fontweight="bold", va="center")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, dpi=160, facecolor=BACKGROUND)
    plt.close(fig)
    print(f"Saved dashboard: {OUTPUT}")
    print(f"Totals: {total_titles:,} titles, {movies:,} movies, {tv_shows:,} TV shows")
    print(f"Countries represented: {country_count:,}")


if __name__ == "__main__":
    main()
