COMMENT ON TABLE person_discounts IS
'Таблица персональных скидок клиентов в пиццериях';

COMMENT ON COLUMN person_discounts.id IS
'Уникальный идентификатор персональной скидки';

COMMENT ON COLUMN person_discounts.person_id IS
'Идентификатор клиента';

COMMENT ON COLUMN person_discounts.pizzeria_id IS
'Идентификатор пиццерии';

COMMENT ON COLUMN person_discounts.discount IS
'Размер персональной скидки клиента в процентах';