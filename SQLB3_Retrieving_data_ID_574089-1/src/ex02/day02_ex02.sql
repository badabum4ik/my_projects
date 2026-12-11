SELECT
    COALESCE(person.name, '-') AS person_name,
    visits.visit_date,
    COALESCE(pizzeria.name, '-') AS pizzeria_name
FROM person
FULL JOIN (
    SELECT *
    FROM person_visits
    WHERE visit_date BETWEEN DATE '2022-01-01'
                         AND DATE '2022-01-03'
) AS visits
    ON person.id = visits.person_id
FULL JOIN pizzeria
    ON visits.pizzeria_id = pizzeria.id
ORDER BY
    person_name,
    visit_date,
    pizzeria_name;