SELECT
    name || ' (age:' || CAST(age AS VARCHAR) || ',gender:''' || gender ||
    ''',address:''' || address || ''')' AS person_information
FROM person
ORDER BY person_information ASC;