from airflow import DAG
from airflow.operators.bash_operator import BashOperator

from datetime import datetime, timedelta


# mostra uma mensagem quando a execucao termina com sucesso
def callback_sucesso(context):
    print('execucao concluida com sucesso')


# mostra uma mensagem quando ocorre uma falha
def callback_falha(context):
    print('ocorreu uma falha na execucao')


default_args = {
    'start_date': datetime(2019, 1, 1),
    'owner': 'Airflow',
    'email': 'testedasilva@test.com',
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
    'on_success_callback': callback_sucesso,
    'on_failure_callback': callback_falha
}


with DAG(
    dag_id='callbacks_pratica',
    schedule_interval='@daily',
    default_args=default_args,
    catchup=False
) as dag:

    # executa uma tarefa simples para testar o callback
    executar = BashOperator(
        task_id='executar',
        bash_command="echo 'tarefa executada'"
    )
