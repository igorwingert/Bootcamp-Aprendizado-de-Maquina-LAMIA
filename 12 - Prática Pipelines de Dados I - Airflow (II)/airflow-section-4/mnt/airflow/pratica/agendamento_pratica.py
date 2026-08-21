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


with DAG(
    dag_id='agendamento_pratica',
    schedule_interval='30 8 * * *',
    default_args=default_args,
    catchup=False
) as dag:

    # inicia a rotina agendada
    iniciar = BashOperator(
        task_id='iniciar',
        bash_command="echo 'iniciando rotina diaria'"
    )

    # finaliza a rotina
    finalizar = BashOperator(
        task_id='finalizar',
        bash_command="echo 'rotina finalizada'"
    )

    iniciar >> finalizar
