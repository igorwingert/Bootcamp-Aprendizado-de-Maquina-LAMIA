import airflow

from airflow.models import DAG
from airflow.operators.dummy_operator import DummyOperator
from airflow.operators.python_operator import PythonOperator, BranchPythonOperator


default_args = {
    'owner': 'airflow',
    'start_date': airflow.utils.dates.days_ago(1),
}


# cria alguns dados simples para serem processados
def criar_dados():
    vendas = {
        'produto_a': 120,
        'produto_b': 80,
        'produto_c': 150
    }

    return vendas


# recupera as vendas pelo xcom e calcula o total
def calcular_total(**context):
    vendas = context['ti'].xcom_pull(task_ids='criar_dados')

    total = sum(vendas.values())

    print('total de vendas:', total)

    return total


# verifica se o valor atingiu a meta e escolhe o caminho
def verificar_meta(**context):
    total = context['ti'].xcom_pull(task_ids='calcular_total')

    if total >= 300:
        return 'meta_atingida'

    return 'meta_nao_atingida'


# mensagem quando a meta for atingida
def meta_atingida():
    print('meta de vendas atingida')


# mensagem quando a meta nao for atingida
def meta_nao_atingida():
    print('meta de vendas nao atingida')


with DAG(
    dag_id='vendas_pratica',
    default_args=default_args,
    schedule_interval='@once'
) as dag:

    criar_dados_task = PythonOperator(
        task_id='criar_dados',
        python_callable=criar_dados
    )

    calcular_total_task = PythonOperator(
        task_id='calcular_total',
        python_callable=calcular_total,
        provide_context=True
    )

    verificar_meta_task = BranchPythonOperator(
        task_id='verificar_meta',
        python_callable=verificar_meta,
        provide_context=True
    )

    meta_atingida_task = PythonOperator(
        task_id='meta_atingida',
        python_callable=meta_atingida
    )

    meta_nao_atingida_task = PythonOperator(
        task_id='meta_nao_atingida',
        python_callable=meta_nao_atingida
    )

    finalizar = DummyOperator(
        task_id='finalizar',
        trigger_rule='one_success'
    )

    criar_dados_task >> calcular_total_task >> verificar_meta_task

    verificar_meta_task >> meta_atingida_task >> finalizar
    verificar_meta_task >> meta_nao_atingida_task >> finalizar