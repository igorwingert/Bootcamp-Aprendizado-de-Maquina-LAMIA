from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.operators.bash_operator import BashOperator
from airflow.operators.hive_operator import HiveOperator

from datetime import datetime, timedelta

import csv
import requests


default_args = {
    'owner': 'airflow',
    'start_date': datetime(2019, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=1)
}


# busca algumas cotacoes e salva o resultado em csv
def buscar_cotacoes():
    url = 'https://api.frankfurter.app/latest?from=EUR&to=USD,GBP,JPY'

    resposta = requests.get(url)
    dados = resposta.json()

    arquivo = '/usr/local/airflow/dags/files/cambio_pratica.csv'

    with open(arquivo, 'w') as csvfile:
        writer = csv.writer(csvfile)

        for moeda, valor in dados['rates'].items():
            writer.writerow([
                dados['base'],
                moeda,
                valor,
                dados['date']
            ])


with DAG(
    dag_id='pipeline_cambio_pratica',
    schedule_interval='@daily',
    default_args=default_args,
    catchup=False
) as dag:

    # executa a coleta das cotacoes
    coletar_cotacoes = PythonOperator(
        task_id='coletar_cotacoes',
        python_callable=buscar_cotacoes
    )

    # envia o arquivo gerado para o hdfs
    salvar_no_hdfs = BashOperator(
        task_id='salvar_no_hdfs',
        bash_command="""
            hdfs dfs -mkdir -p /cambio_pratica && \
            hdfs dfs -put -f $AIRFLOW_HOME/dags/files/cambio_pratica.csv /cambio_pratica
        """
    )

    # cria uma tabela externa utilizando o arquivo armazenado no hdfs
    criar_tabela = HiveOperator(
        task_id='criar_tabela',
        hive_cli_conn_id='hive_conn',
        hql="""
            CREATE EXTERNAL TABLE IF NOT EXISTS cambio_pratica(
                base STRING,
                moeda STRING,
                valor DOUBLE,
                data STRING
            )
            ROW FORMAT DELIMITED
            FIELDS TERMINATED BY ','
            STORED AS TEXTFILE
            LOCATION '/cambio_pratica'
        """
    )

    # define a ordem de execucao do pipeline
    coletar_cotacoes >> salvar_no_hdfs >> criar_tabela
