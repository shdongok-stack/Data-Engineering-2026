_Для красивого оформления README.md использовался ИИ_

# ДЗ-1: ETL-pipeline

## Источник данных

- Датасет: файл Excel с данными о продажах велосипедов и аксессуаров Europe Bike Store Sales — Kaggle (https://www.kaggle.com/datasets/prepinstaprime/europe-bike-store-sales?resource=download)
- Объем: 113 036 строк, 18 колонок
- Почему выбран: интересуюсь аналитикой продаж, поэтому выбрал данный датасет, который позволяет анализировать спрос на товары и P&L
- Расположение файла: `data/Sales_2026.xlsx`

## Схема начальных данных и целевой таблицы

Целевая таблица — stg.sales в PostgreSQL 15

| Поле Excel | Тип исходных данных | Поле PostgreSQL | Тип PostgreSQL | Пример значения |
|---|---|---|---|---|
| Date | String | date | DATE | 2013-11-26 |
| Day | Integer | day | INTEGER | 26 |
| Month | String | month | VARCHAR(20) | November |
| Year | Integer | year | INTEGER | 2013 |
| Customer_Age | Integer | customer_age | INTEGER | 19 |
| Age_Group | String | age_group | VARCHAR(50) | Youth (<25) |
| Customer_Gender | String | customer_gender | VARCHAR(10) | M |
| Country | String | country | VARCHAR(100) | Canada |
| State | String | state | VARCHAR(100) | British Columbia |
| Product_Category | String | product_category | VARCHAR(100) | Accessories |
| Sub_Category | String | sub_category | VARCHAR(100) | Bike Racks |
| Product | String | product | VARCHAR(255) | Hitch Rack - 4-Bike |
| Order_Quantity | Integer | order_quantity | INTEGER | 8 |
| Unit_Cost | Integer | unit_cost | NUMERIC(12,2) | 45 |
| Unit_Price | Integer | unit_price | NUMERIC(12,2) | 120 |
| Profit | Integer | profit | NUMERIC(14,2) | 590 |
| Cost | Integer | cost | NUMERIC(14,2) | 360 |
| Revenue | Integer | revenue | NUMERIC(14,2) | 950 |

В таблице stg.sales дополнительно созданы следующие поля:

| Поле | Тип данных | Описание |
|---|---|---|
| sale_id | BIGSERIAL PRIMARY KEY | Идентификатор записи |
| loaded_at | TIMESTAMP DEFAULT NOW() | Время загрузки |

## Архитектура пайплайна

Excel --> Jupyter Notebook (Extract --> Transform --> Load) --> PostgreSQL

1. Extract — чтение данных из excel с помощью pandas
2. Transform — преобразование названий столбцов и типа даты
3. Load — загрузка данных в PostgreSQL через psycopg2

## Как запустить проект

1. Клонировать репозиторий

```bash
git clone https://github.com/shdongok-stack/Data-Engineering-2026.git hw-1
cd hw-1
```

2. Скачать файл из Kaggle и положить его в `data/Sales_2026.xlsx`

3. Скопировать `.env.example` в `.env` и задать локальный пароль

```bash
cp .env.example .env
```
4. Запустить Docker Desktop

5. Запусттить PostgreSQL и проверить контейнер:

```bash
docker compose up -d
docker compose ps
```

6. Создать виртуальное окружение и установить зависимости:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

7. Запустить Jupyter Notebook

8. Выполнить все ячейки ноутбука

9. Проверить количество записей в PostgreSQL

```bash
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT COUNT(*) FROM stg.sales;"'
```

## 5. Результат выполнения

В таблицу `stg.sales` успешно загружено 113 036 строк

Результат - Количество строк: 113036

При повторном запуске количество записей не увеличивается

![Результат ETL](pics/Результаты.png)

## 6. Что можно улучшить

Добавить логирование этапов ETL
