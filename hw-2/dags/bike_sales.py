# Основная структура взята из материалов семинара 4
from datetime import timedelta
import pendulum
from airflow import DAG
from airflow.models.param import Param
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="bike_sales",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1, "retry_delay": timedelta(seconds=5)},
    params={"batch": Param("batch_1", type="string", enum=["batch_1", "batch_2", "batch_3"])},
) as dag:

    # Передаем батч в Airflow
    task_env = {"BATCH": "{{ params.batch }}"}

    stage = BashOperator(
        task_id="stage",
        bash_command='python /app/scripts/sales.py stage "$BATCH"',
        env=task_env,
        append_env=True,
        skip_on_exit_code=None,
    )

    validate = BashOperator(
        task_id="validate",
        bash_command='python /app/scripts/sales.py validate "$BATCH"',
        env=task_env,
        append_env=True,
        skip_on_exit_code=None,
    )

    merge = BashOperator(
        task_id="merge",
        bash_command='python /app/scripts/sales.py merge "$BATCH"',
        env=task_env,
        append_env=True,
        skip_on_exit_code=None,
    )

    report = BashOperator(
        task_id="report",
        bash_command='python /app/scripts/sales.py report "$BATCH"',
        env=task_env,
        append_env=True,
        skip_on_exit_code=None,
    )

    stage >> validate >> merge >> report