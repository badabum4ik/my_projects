SELECT
    person_order.order_date,
    person.name || ' (age:' ||
    CAST(person.age AS VARCHAR) || ')' AS person_information
FROM person_order
JOIN person
    ON person.id = person_order.person_id
ORDER BY order_date ASC, person_information ASC;