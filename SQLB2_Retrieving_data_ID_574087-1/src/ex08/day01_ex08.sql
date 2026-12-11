SELECT
    person_order.order_date,
    p.name || ' (age:' ||
    CAST(p.age AS VARCHAR) || ')' AS person_information
FROM person_order
NATURAL JOIN (
    SELECT
        id AS person_id,
        name,
        age
    FROM person
) AS p
ORDER BY order_date ASC, person_information ASC;