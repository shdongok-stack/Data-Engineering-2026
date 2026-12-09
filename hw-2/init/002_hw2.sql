-- Часть структуры взята из материалов семинара 4

-- Добавляем информацию об источнике
ALTER TABLE stg.sales
    ADD COLUMN original_file TEXT,
    ADD COLUMN original_row INTEGER,
    ADD COLUMN batch_id TEXT,
    ADD UNIQUE (original_file, original_row);

-- Создаем слой для продаж прошедших валидацию
CREATE SCHEMA ods;

CREATE TABLE ods.sales (
    sale_id BIGINT NOT NULL,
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
    loaded_at TIMESTAMP DEFAULT NOW(),

    original_file TEXT,
    original_row INTEGER,
    batch_id TEXT,

    PRIMARY KEY (original_file, original_row)
);

-- Сохраняем информацию о каждом батче
CREATE TABLE stg.batches (
    batch_id TEXT PRIMARY KEY,
    applied BOOLEAN NOT NULL DEFAULT FALSE
);