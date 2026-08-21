from airflow import DAG
from airflow.operators.bash_operator import BashOperator

from datetime import datetime, timedelta

default_args = {
    'start_date': datetime(2019, 1, 1),
    'owner': 'Airflow',
    'email': 'testedasilva@test.com',
    'retries': 3,
    'retry_delay': timedelta(minutes=5)
}

# catchup desativado evita a criacao automatica de execucoes passadas
with DAG(dag_id='backfill', schedule_interval="0 0 * * *", default_args=default_args, catchup=False) as dag:

    # Task 1
    bash_task_1 = BashOperator(
        task_id='bash_task_1', bash_command="echo 'first task'")

    # Task 2
    bash_task_2 = BashOperator(
        task_id='bash_task_2', bash_command="echo 'second task'")

    # define a ordem das duas tarefas
    bash_task_1 >> bash_task_2
