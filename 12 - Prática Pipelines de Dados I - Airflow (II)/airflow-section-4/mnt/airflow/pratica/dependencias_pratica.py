from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.operators.dummy_operator import DummyOperator

from datetime import datetime, timedelta


default_args = {
    'start_date': datetime(2019, 1, 1),
    'owner': 'Airflow',
    'email': 'testedasilva@test.com',
    'retries': 3,
    'retry_delay': timedelta(minutes=5)
}


# prepara os dados antes do processamento
def preparar_dados():
    print('dados preparados')


# simula o processamento dos dados
def processar_dados():
    print('dados processados')


with DAG(
    dag_id='dependencias_pratica',
    schedule_interval='0 10 * * *',
    default_args=default_args,
    catchup=False
) as dag:

    inicio = DummyOperator(
        task_id='inicio',
        wait_for_downstream=True
    )

    preparar = PythonOperator(
        task_id='preparar',
        python_callable=preparar_dados
    )

    processar = PythonOperator(
        task_id='processar',
        python_callable=processar_dados
    )

    fim = DummyOperator(
        task_id='fim'
    )

    # define a ordem das tarefas
    inicio >> preparar >> processar >> fim
