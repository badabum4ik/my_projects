CREATE SEQUENCE seq_person_discounts
START 1;

SELECT setval(
    'seq_person_discounts',
    (SELECT MAX(id) + 1 FROM person_discounts),
    false
);

ALTER TABLE person_discounts
ALTER COLUMN id
SET DEFAULT nextval('seq_person_discounts');