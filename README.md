# netflix-content-analysis

How has Netflix's catalog changed, and where could it go next? An end-to-end analysis of 8,807 titles using Python, SQL, Excel and Power BI.

## Power BI Dashboard
Interactive filters for type, year added and rating.

![Power BI dashboard](images/powerbi_dashboard.png)

## Data
[Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) by Shivam Bansal (Kaggle), 8,807 rows × 12 columns, titles added up to September 2021.

## Workflow
1. **Clean (Pandas):** fixed 3 durations entered in the rating column, parsed dates, split movie minutes and TV seasons, grouped ratings into audiences.
2. **Model:** split multi-value genre and country fields into bridge tables; merged Movie/TV genre labels; removed non-genre tags such as "International Movies".
3. **Analyze (SQL):** 10 queries using CTEs and window functions (`LAG`, `ROW_NUMBER`).
4. **Visualize:** Matplotlib charts, Excel dashboard with live formulas, and Power BI (see `powerbi/PowerBI_Guide.md`).

## Key Insights
- Movies are 69.6% of the catalog (6,131 vs 2,676 TV shows).
- Additions grew from 429 (2016) to a peak of 2,016 (2019), then fell 6.8% in 2020. 2021 covers only part of the year.
- Dramas (3,190), Comedies (2,255) and Documentaries (1,264) are the top genres.
- The US (3,690), India (1,046) and UK (806) lead. India's catalog is 92% movies; South Korea's is only 26.4% movies.
- 45.5% of titles are rated for adults.
- 67% of TV shows have only one season in the catalog.
- Average movie length fell from about 112 min (2000s releases) to 94 min (2020s releases).

## Recommendations (hypotheses to test with viewing data)
- India is movie-heavy, so test more Indian series.
- Kids & Family ranks fourth overall; check whether key markets are under-served.
- Study why so many shows have one season before changing renewal strategy (newer shows may simply not have a second season yet).

## Limitations
This is a catalog snapshot: no viewership or revenue data, and removed titles are missing. Country counts include co-productions, so totals exceed the number of titles; 831 titles have no country.

## Run
```
pip install pandas matplotlib openpyxl
python python/01_clean.py
python python/02_analysis.py
python python/03_excel.py
python python/04_dashboard_image.py
```

## Python Charts

![Trend](images/content_trend.png)
![Heatmap](images/monthly_heatmap.png)
![Genres](images/top_genres.png)
![Countries](images/top_countries.png)