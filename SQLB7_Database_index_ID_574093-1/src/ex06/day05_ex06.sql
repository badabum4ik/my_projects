DROP INDEX IF EXISTS idx_1;

EXPLAIN ANALYZE
SELECT
    m.pizza_name AS pizza_name,
    MAX(pz.rating) OVER (
        PARTITION BY pz.rating
        ORDER BY pz.rating
        ROWS BETWEEN UNBOUNDED PRECEDING
        AND UNBOUNDED FOLLOWING
    ) AS k
FROM menu AS m
INNER JOIN pizzeria AS pz
    ON m.pizzeria_id = pz.id
ORDER BY 1, 2;

CREATE INDEX idx_1
ON pizzeria (rating, id);

EXPLAIN ANALYZE
SELECT
    m.pizza_name AS pizza_name,
    MAX(pz.rating) OVER (
        PARTITION BY pz.rating
        ORDER BY pz.rating
        ROWS BETWEEN UNBOUNDED PRECEDING
        AND UNBOUNDED FOLLOWING
    ) AS k
FROM menu AS m
INNER JOIN pizzeria AS pz
    ON m.pizzeria_id = pz.id
ORDER BY 1, 2;