WITH dates AS (
    SELECT generated_date::date AS visit_date
    FROM generate_series(
        DATE '2022-01-01',
        DATE '2022-01-10',
        INTERVAL '1 day'
    ) AS generated_dates(generated_date)
)

SELECT dates.visit_date AS missing_date
FROM dates
LEFT JOIN person_visits
    ON dates.visit_date = person_visits.visit_date
   AND (
        person_visits.person_id = 1
        OR person_visits.person_id = 2
   )
WHERE person_visits.id IS NULL
ORDER BY missing_date ASC;