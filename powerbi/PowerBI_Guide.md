# Power BI Dashboard: Build Guide (about 1 hour)

## Load and model
1. Get Data → Text/CSV → load `titles.csv`, `title_genre.csv`, `title_country.csv` from `data/processed`.
2. Model view: `titles[show_id]` (one) → `title_genre[show_id]` (many), and the same for `title_country`. Single filter direction.

## DAX measures
```
Total Titles = DISTINCTCOUNT(titles[show_id])
Movies = CALCULATE([Total Titles], titles[type] = "Movie")
TV Shows = CALCULATE([Total Titles], titles[type] = "TV Show")
Movie % = DIVIDE([Movies], [Total Titles])
Genre Titles = DISTINCTCOUNT(title_genre[show_id])
Country Titles = DISTINCTCOUNT(title_country[show_id])
Titles PY = CALCULATE([Total Titles], FILTER(ALL(titles[year_added]), titles[year_added] = MAX(titles[year_added]) - 1))
YoY % = DIVIDE([Total Titles] - [Titles PY], [Titles PY])
```
`YoY %` is meant for visuals that have `year_added` on the axis. 2021 is a partial year.

## Pages
1. **Overview:** 4 cards (Total, Movies, TV Shows, Movie %), line chart by year_added with type as legend, donut by audience.
2. **Genres and Countries:** top 10 bar charts (Top N filter), filled map using `country`, matrix of country × genre.
3. **Trends:** YoY % column chart, matrix of year × month with color scale.

Slicers: type, year_added, rating. Theme colors: #E50914, #221F1F, #F5F5F1.

Save as `powerbi/Netflix_Dashboard.pbix`, take screenshots into `images/`, and add them to the README.
