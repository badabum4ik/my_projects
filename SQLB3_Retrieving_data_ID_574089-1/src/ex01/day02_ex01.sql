SELECT generated_date::date AS missing_date
FROM generate_series(
    DATE '2022-01-01',
    DATE '2022-01-10',
    INTERVAL '1 day'
) AS dates(generated_date)
LEFT JOIN person_visits
    ON person_visits.visit_date = generated_date::date
   AND (
        person_visits.person_id = 1
        OR person_visits.person_id = 2
   )
WHERE person_visits.id IS NULL
ORDER BY missing_date ASC;