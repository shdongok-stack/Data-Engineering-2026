CREATE SCHEMA IF NOT EXISTS stg;

CREATE TABLE IF NOT EXISTS stg.sales (
    sale_id BIGSERIAL PRIMARY KEY,
    date DATE,
    day INTEGER,
    month VARCHAR(20),
    year INTEGER,
    customer_age INTEGER,
    age_group VARCHAR(50),
    customer_gender VARCHAR(10),
    country VARCHAR(100),
    state VARCHAR(100),
    product_category VARCHAR(100),
    sub_category VARCHAR(100),
    product VARCHAR(255),
    order_quantity INTEGER,
    unit_cost NUMERIC(12, 2),
    unit_price NUMERIC(12, 2),
    profit NUMERIC(14, 2),
    cost NUMERIC(14, 2),
    revenue NUMERIC(14, 2),
    loaded_at TIMESTAMP DEFAULT NOW()
);
