from airflow import DAG
from airflow.operators.python_operator import PythonOperator

from datetime import datetime, timedelta

from funcoes_pratica import iniciar_processo, finalizar_processo


default_args = {
    'start_date': datetime(2019, 1, 1),
    'owner': 'Airflow',
    'email': 'testedasilva@test.com',
    'retries': 3,
    'retry_delay': timedelta(minutes=5)
}


with DAG(
    dag_id='modularizacao_pratica',
    schedule_interval='@daily',
    default_args=default_args,
    catchup=False
) as dag:

    # utiliza uma funcao importada de outro arquivo
    iniciar = PythonOperator(
        task_id='iniciar',
        python_callable=iniciar_processo
    )

    finalizar = PythonOperator(
        task_id='finalizar',
        python_callable=finalizar_processo
    )

    iniciar >> finalizar
