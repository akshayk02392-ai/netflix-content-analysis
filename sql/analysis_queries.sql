-- Netflix Content Analysis (SQLite). Tables: titles, title_country, title_genre

-- Q1. Movies vs TV Shows share
SELECT type, COUNT(*) AS titles,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM titles GROUP BY type;

-- Q2. Top 10 genres
SELECT genre, COUNT(*) AS titles FROM title_genre
GROUP BY genre ORDER BY titles DESC LIMIT 10;

-- Q3. Top 10 countries, with each country's movie share
SELECT c.country, COUNT(*) AS titles,
       ROUND(100.0 * SUM(t.type = 'Movie') / COUNT(*), 1) AS movie_pct
FROM title_country c JOIN titles t USING (show_id)
GROUP BY c.country ORDER BY titles DESC LIMIT 10;

-- Q4. Titles added per year with year-over-year growth (2021 is partial)
WITH y AS (SELECT year_added, COUNT(*) AS titles FROM titles
           WHERE year_added IS NOT NULL GROUP BY year_added)
SELECT year_added, titles,
       ROUND(100.0 * (titles - LAG(titles) OVER (ORDER BY year_added))
             / LAG(titles) OVER (ORDER BY year_added), 1) AS yoy_pct
FROM y;

-- Q5. Top 3 genres in each of the top 5 countries
WITH top_c AS (SELECT country FROM title_country GROUP BY country
               ORDER BY COUNT(*) DESC LIMIT 5),
r AS (SELECT c.country, g.genre, COUNT(*) AS titles,
             ROW_NUMBER() OVER (PARTITION BY c.country ORDER BY COUNT(*) DESC) AS rn
      FROM title_country c JOIN title_genre g USING (show_id)
      WHERE c.country IN (SELECT country FROM top_c)
      GROUP BY c.country, g.genre)
SELECT country, genre, titles FROM r WHERE rn <= 3 ORDER BY country, rn;

-- Q6. Median years between release and Netflix arrival
WITH r AS (SELECT type, years_to_netflix AS v,
             ROW_NUMBER() OVER (PARTITION BY type ORDER BY years_to_netflix) AS rn,
             COUNT(*) OVER (PARTITION BY type) AS n
           FROM titles WHERE years_to_netflix IS NOT NULL)
SELECT type, AVG(v) AS median_years FROM r
WHERE rn IN ((n + 1) / 2, (n + 2) / 2) GROUP BY type;

-- Q7. Audience mix
SELECT audience, COUNT(*) AS titles,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM titles GROUP BY audience ORDER BY titles DESC;

-- Q8. TV shows that lasted only one season
SELECT ROUND(100.0 * SUM(tv_seasons = 1) / COUNT(*), 1) AS one_season_pct
FROM titles WHERE type = 'TV Show';

-- Q9. Average movie length by release decade
SELECT (release_year / 10) * 10 AS decade, COUNT(*) AS movies,
       ROUND(AVG(movie_minutes), 1) AS avg_minutes
FROM titles WHERE type = 'Movie' GROUP BY decade HAVING COUNT(*) >= 30;

-- Q10. Busiest months for new additions
SELECT month_added, COUNT(*) AS titles FROM titles
WHERE month_added IS NOT NULL GROUP BY month_added ORDER BY titles DESC;
