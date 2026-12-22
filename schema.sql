-- Safe to run repeatedly.
CREATE TABLE IF NOT EXISTS people (
    id            SERIAL PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    city          VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL
);

-- Insert sample rows only when the table is empty.
INSERT INTO people (name, city, date_of_birth)
SELECT v.name, v.city, v.dob
FROM (VALUES
    ('Alice Johnson',  'Seattle',   DATE '1990-04-12'),
    ('Bob Smith',      'Austin',    DATE '1985-09-30'),
    ('Carla Gomez',    'Miami',     DATE '2010-01-05'),
    ('David Lee',      'Chicago',   DATE '1972-11-21'),
    ('Emma Brown',     'Denver',    DATE '2001-06-17'),
    ('Farid Khan',     'Boston',    DATE '1958-03-08'),
    ('Grace Kim',      'Portland',  DATE '1995-12-25'),
    ('Hiro Tanaka',    'San Jose',  DATE '1948-07-02')
) AS v(name, city, dob)
WHERE NOT EXISTS (SELECT 1 FROM people);
