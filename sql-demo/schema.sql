-- Independently written PostgreSQL fixture for the portfolio queries.
-- Run only in a disposable, empty database.
BEGIN;
CREATE TABLE person (
    id bigint PRIMARY KEY,
    name text NOT NULL,
    age integer NOT NULL CHECK (age >= 0),
    gender text NOT NULL CHECK (gender IN ('male', 'female')),
    address text
);
CREATE TABLE pizzeria (
    id bigint PRIMARY KEY,
    name text NOT NULL,
    rating numeric NOT NULL CHECK (rating >= 0 AND rating <= 5)
);
CREATE TABLE menu (
    id bigint PRIMARY KEY,
    pizzeria_id bigint NOT NULL REFERENCES pizzeria,
    pizza_name text NOT NULL,
    price numeric NOT NULL CHECK (price >= 0)
);
CREATE TABLE person_visits (
    id bigint PRIMARY KEY,
    person_id bigint NOT NULL REFERENCES person,
    pizzeria_id bigint NOT NULL REFERENCES pizzeria,
    visit_date date NOT NULL
);
CREATE TABLE person_order (
    id bigint PRIMARY KEY,
    person_id bigint NOT NULL REFERENCES person,
    menu_id bigint NOT NULL REFERENCES menu,
    order_date date NOT NULL
);

-- Literal names used by existing queries remain usable; all rows are synthetic.
INSERT INTO person (id, name, age, gender, address) VALUES
    (1, 'Anna', 29, 'female', 'Kazan'),
    (2, 'Denis', 27, 'male', 'Moscow'),
    (3, 'Dmitriy', 34, 'male', 'Samara'),
    (4, 'Irina', 31, 'female', 'Kazan'),
    (5, 'Andrey', 22, 'male', 'Moscow'),
    (6, 'Elena', 19, 'female', 'Saint-Petersburg'),
    (7, 'Maxim', 38, 'male', 'Kazan'),
    (8, 'Olga', 25, 'female', 'Moscow'),
    (9, 'Nina', 42, 'female', 'Perm');
INSERT INTO pizzeria (id, name, rating) VALUES
    (1, 'North Oven', 4.1),
    (2, 'Dominos', 4.7),
    (3, 'South Oven', 3.8),
    (4, 'City Oven', 4.4),
    (5, 'River Oven', 3.0),
    (6, 'Forest Oven', 4.8);

-- Three menu entries per restaurant, generated without the original dump.
INSERT INTO menu (id, pizzeria_id, pizza_name, price)
SELECT (p.id - 1) * 3 + v.pos, p.id, v.pizza, 580 + p.id * 35 + v.pos * 55
FROM pizzeria AS p
CROSS JOIN (VALUES
    (1, 'cheese pizza'), (2, 'pepperoni pizza'), (3, 'mushroom pizza')
) AS v(pos, pizza);

INSERT INTO person_visits (id, person_id, pizzeria_id, visit_date)
SELECT n, ((n - 1) % 8) + 1, ((n * 3 + n / 4) % 5) + 1,
       DATE '2022-01-01' + ((n * 2 + n / 5) % 10)::integer
FROM generate_series(1, 26) AS n;
INSERT INTO person_order (id, person_id, menu_id, order_date)
SELECT n, ((n - 1) % 8) + 1, ((n * 5 + n / 3) % 18) + 1,
       DATE '2022-01-01' + ((n + n / 4) % 10)::integer
FROM generate_series(1, 30) AS n;
COMMIT;
