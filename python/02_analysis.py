"""Run the SQL queries and save charts."""
from pathlib import Path
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "images"; IMG.mkdir(exist_ok=True)
con = sqlite3.connect(ROOT / "data/processed/netflix.db")
sql = (ROOT / "sql/analysis_queries.sql").read_text()
q = []
for i, stmt in enumerate([s for s in sql.split(";") if s.strip()], 1):
    q.append(pd.read_sql(stmt, con))
    print(f"\n--- Q{i} ---\n{q[-1].to_string(index=False)}")

def save(name, title):
    plt.title(title, fontweight="bold"); plt.tight_layout()
    plt.savefig(IMG / name, dpi=150); plt.close()

plt.figure(figsize=(8, 5)); d = q[1].iloc[::-1]
plt.barh(d.genre, d.titles, color="#E50914"); save("top_genres.png", "Top 10 Genres")
plt.figure(figsize=(8, 5)); d = q[2].iloc[::-1]
plt.barh(d.country, d.titles, color="#221F1F"); save("top_countries.png", "Top 10 Countries")
t = pd.read_sql("SELECT year_added, type, COUNT(*) n FROM titles WHERE year_added IS NOT NULL GROUP BY 1,2", con)
t.pivot(index="year_added", columns="type", values="n").fillna(0).plot(marker="o", figsize=(9, 5), color=["#E50914", "#221F1F"])
plt.xlabel("Year added (2021: till September)"); save("content_trend.png", "Content Added per Year")
h = pd.read_sql("SELECT year_added y, month_added m, COUNT(*) n FROM titles WHERE year_added>=2016 GROUP BY 1,2", con)
p = h.pivot(index="y", columns="m", values="n")
plt.figure(figsize=(9, 4)); plt.imshow(p, cmap="Reds", aspect="auto"); plt.colorbar(label="Titles")
plt.yticks(range(len(p)), p.index.astype(int)); plt.xticks(range(12), "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())
save("monthly_heatmap.png", "Release Calendar Heatmap")
con.close()
