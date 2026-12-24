-- Demo data. Run right after schema.sql (fresh tables, so ids start at 1).

INSERT INTO users (name, email) VALUES
    ('Ravi Shah',  'ravi@example.com'),     -- id 1
    ('Asha Mehta', 'asha@example.com');     -- id 2

INSERT INTO categories (user_id, name, description) VALUES
    (1, 'Food',      'Groceries and eating out'),   -- id 1
    (1, 'Rent',      'House rent'),                  -- id 2
    (1, 'Transport', 'Fuel, metro, cabs'),           -- id 3
    (1, 'Shopping',  'Clothes and gifts'),           -- id 4
    (2, 'Food',      'Groceries'),                   -- id 5 (same name, different user: allowed)
    (2, 'Bills',     'Electricity and internet');    -- id 6

INSERT INTO expenses (user_id, category_id, amount, description, expense_date) VALUES
    (1, 2, 18000.00, 'October rent',   '2026-10-01'),
    (1, 1,   450.50, 'Groceries',      '2026-10-05'),
    (1, 3,  1200.00, 'Fuel',           '2026-10-08'),
    (1, 1,   320.00, 'Dinner',         '2026-10-15'),
    (1, 4,  2499.00, 'Shoes',          '2026-10-20'),
    (1, 2, 18000.00, 'November rent',  '2026-11-01'),
    (1, 1,  1250.75, 'Groceries',      '2026-11-06'),
    (1, 3,   950.00, 'Metro card',     '2026-11-12'),
    (1, 1,   180.00, 'Coffee',         '2026-11-18'),
    (1, 4,  3999.00, 'Gifts',          '2026-11-25'),
    (1, 2, 18000.00, 'December rent',  '2026-12-01'),
    (1, 1,   860.25, 'Groceries',      '2026-12-04'),
    (1, 3,  1100.00, 'Fuel',           '2026-12-10'),
    (1, 1,   250.50, 'Lunch',          '2026-12-15'),
    (1, 4,  1599.00, 'Jacket',         '2026-12-20'),
    (2, 5,   600.00, 'Groceries',      '2026-12-03'),
    (2, 6,  1450.00, 'Electricity',    '2026-12-07'),
    (2, 6,   799.00, 'Internet',       '2026-12-12');

INSERT INTO incomes (user_id, source, amount, description, income_date) VALUES
    (1, 'Salary',    75000.00, 'October salary',   '2026-10-01'),
    (1, 'Salary',    75000.00, 'November salary',  '2026-11-01'),
    (1, 'Freelance', 12000.00, 'Website project',  '2026-11-20'),
    (1, 'Salary',    75000.00, 'December salary',  '2026-12-01'),
    (2, 'Salary',    52000.00, 'December salary',  '2026-12-01');