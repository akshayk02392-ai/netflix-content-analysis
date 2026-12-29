"""Clean the raw Netflix file and build a star-style model (CSV + SQLite)."""
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data/raw/netflix_titles.csv", ROOT / "data/processed"
OUT.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW)

# 1. Data-quality fix: some rows have the duration typed into the rating column
bad = df["rating"].astype(str).str.endswith("min")
df.loc[bad, "duration"] = df.loc[bad, "rating"]
df.loc[bad, "rating"] = None
df["rating"] = df["rating"].fillna("Unknown")

# 2. Dates
df["date_added"] = pd.to_datetime(df["date_added"].str.strip(), format="%B %d, %Y", errors="coerce")
df["year_added"] = df["date_added"].dt.year.astype("Int64")
df["month_added"] = df["date_added"].dt.month.astype("Int64")
df["years_to_netflix"] = (df["year_added"] - df["release_year"]).where(lambda s: s >= 0)

# 3. Duration: minutes for movies, seasons for TV shows
num = df["duration"].str.extract(r"(\d+)")[0].astype("Int64")
df["movie_minutes"] = num.where(df["type"] == "Movie")
df["tv_seasons"] = num.where(df["type"] == "TV Show")

# 4. Audience group from rating
groups = {"Kids": ["G", "TV-Y", "TV-G", "TV-Y7", "TV-Y7-FV", "PG", "TV-PG"],
          "Teens": ["PG-13", "TV-14"], "Adults": ["R", "TV-MA", "NC-17"]}
lookup = {r: g for g, rs in groups.items() for r in rs}
df["audience"] = df["rating"].map(lookup).fillna("Unrated")

titles = df[["show_id", "type", "title", "release_year", "date_added", "year_added",
             "month_added", "years_to_netflix", "rating", "audience",
             "movie_minutes", "tv_seasons"]]

def explode(col, name):
    t = df[["show_id", col]].dropna().copy()
    t[name] = t[col].str.split(",")
    t = t.explode(name)
    t[name] = t[name].str.strip()
    return t.loc[t[name] != "", ["show_id", name]].drop_duplicates()

countries = explode("country", "country")

# 5. Genres: merge Movie/TV labels; "International" and generic labels are tags, not genres
genre_map = {
    "TV Dramas": "Dramas", "TV Comedies": "Comedies", "Stand-Up Comedy & Talk Shows": "Stand-Up Comedy",
    "TV Action & Adventure": "Action & Adventure", "TV Horror": "Horror", "Horror Movies": "Horror",
    "TV Thrillers": "Thrillers", "TV Mysteries": "Mysteries", "Crime TV Shows": "Crime",
    "Docuseries": "Documentaries", "Romantic Movies": "Romance", "Romantic TV Shows": "Romance",
    "TV Sci-Fi & Fantasy": "Sci-Fi & Fantasy", "Children & Family Movies": "Kids & Family",
    "Kids' TV": "Kids & Family", "Classic Movies": "Classics", "Classic & Cult TV": "Classics",
    "Sports Movies": "Sports", "Anime Features": "Anime", "Anime Series": "Anime",
    "Independent Movies": "Independent", "Music & Musicals": "Music & Musicals"}
tags = ["International Movies", "International TV Shows", "British TV Shows", "Korean TV Shows",
        "Spanish-Language TV Shows", "Movies", "TV Shows"]
genres = explode("listed_in", "genre")
genres = genres[~genres["genre"].isin(tags)].copy()
genres["genre"] = genres["genre"].replace(genre_map)
genres = genres.drop_duplicates()

con = sqlite3.connect(OUT / "netflix.db")
for name, t in {"titles": titles, "title_country": countries, "title_genre": genres}.items():
    t.to_csv(OUT / f"{name}.csv", index=False, date_format="%Y-%m-%d")
    t = t.copy()
    if name == "titles":
        t["date_added"] = t["date_added"].dt.strftime("%Y-%m-%d")
    t.to_sql(name, con, index=False, if_exists="replace")
    print(name, t.shape)
con.close()
print("Rows with duration fixed:", int(bad.sum()))
