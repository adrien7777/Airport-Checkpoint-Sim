CREATE TABLE IF NOT EXISTS runs (

    id SERIAL PRIMARY KEY,
    run_at TIMESTAMP DEFAULT now(),
    seed INTEGER,
    scenario TEXT,
    passengers INTEGER,
    mean_total REAL

);