from airflow import DAG
from datetime import datetime, timedelta
from airflow.sensors.http_sensor import HttpSensor
from airflow.contrib.sensors.file_sensor import FileSensor
from airflow.operators.python_operator import PythonOperator
from airflow.operators.bash_operator import BashOperator
from airflow.operators.hive_operator import HiveOperator
from airflow.contrib.operators.spark_submit_operator import SparkSubmitOperator
from airflow.operators.email_operator import EmailOperator
from airflow.operators.slack_operator import SlackAPIPostOperator
import json
import csv
import requests

# config padrao utilizadas pelas tarefas da dag
default_args = {
    "owner": "airflow",
    "start_date": datetime(2019, 12, 4),
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "email": "youremail@host.com",
    "retries": 1,
    "retry_delay": timedelta(minutes=5)
}

# Download forex rates according to the currencies
# described in the file forex_currencies.csv

# consulta a api e gera as taxas para as moedas definidas no arquivo csv


def download_rates():
    indata = requests.get(
        'https://api.exchangeratesapi.io/v1/latest?access_key=api_censura_boas_praticas'
    ).json()

    indata['rates']['EUR'] = 1.0

    with open('/usr/local/airflow/dags/files/forex_currencies.csv') as forex_currencies:
        reader = csv.DictReader(forex_currencies, delimiter=';')
        for row in reader:
            base = row['base']
            with_pairs = row['with_pairs'].split(' ')
            outdata = {'base': base, 'rates': {},
                       'last_update': indata['date']}
            for pair in with_pairs:
                outdata['rates'][pair] = indata['rates'][pair] / \
                    indata['rates'][base]
            # salva cada resultado no arquivo que sera utilizado pelas proximas etapas
            with open('/usr/local/airflow/dags/files/forex_rates.json', 'a') as outfile:
                json.dump(outdata, outfile)
                outfile.write('\n')


with DAG(dag_id="forex_data_pipeline",
         schedule_interval="@daily",
         default_args=default_args,
         catchup=False) as dag:

    # verifica se a api de cambio esta disponivel
    is_forex_rates_available = HttpSensor(
        task_id="is_forex_rates_available",
        method='GET',
        http_conn_id='forex_api',
        endpoint='latest?access_key=api_censura_boas_praticas',
        response_check=lambda response: "rates" in response.text,
        poke_interval=5,
        timeout=20
    )
    # verifica se o arquivo com as moedas esta disponivel
    is_forex_currencies_file_available = FileSensor(
        task_id="is_forex_currencies_file_available",
        fs_conn_id="forex_path",
        filepath="forex_currencies.csv",
        poke_interval=5,
        timeout=20
    )

    # executa a funcao que realiza o download das taxas
    downloading_rates = PythonOperator(
        task_id="downloading_rates",
        python_callable=download_rates
    )
    # cria o diretorio no hdfs e envia o arquivo gerados
    saving_rates = BashOperator(
        task_id="saving_rates",
        bash_command="""
            hdfs dfs -mkdir -p /forex && \
            hdfs dfs -put -f $AIRFLOW_HOME/dags/files/forex_rates.json /forex
        """
    )
    creating_forex_rates_table = HiveOperator(  # cria a tabela que recebera os dados processados
        task_id="creating_forex_rates_table",
        hive_cli_conn_id="hive_conn",
        hql="""
            CREATE EXTERNAL TABLE IF NOT EXISTS forex_rates(
                base STRING,
                last_update DATE,
                eur DOUBLE,
                usd DOUBLE,
                nzd DOUBLE,
                gbp DOUBLE,
                jpy DOUBLE,
                cad DOUBLE
            )
            ROW FORMAT DELIMITED
            FIELDS TERMINATED BY ','
            STORED AS TEXTFILE
        """
    )

    # executa o processamento dos dados utilizando spark
    forex_processing = SparkSubmitOperator(
        task_id="forex_processing",
        conn_id="spark_conn",
        application="/usr/local/airflow/dags/scripts/forex_processing_aula.py",
        verbose=False
    )
    # envia notificacoes apos a conclusao do processamento
    sending_email_notification = EmailOperator(
        task_id="sending_email",
        to="airflow_course@yopmail.com",
        subject="forex_data_pipeline",
        html_content="<h3>forex_data_pipeline succeeded</h3>"
    )

    sending_slack_notification = SlackAPIPostOperator(
        task_id="sending_slack",
        token="api_censura_boas_praticas",
        username="airflow",
        text="DAG forex_data_pipeline: DONE",
        channel="#airflow-exploit"
    )
    # define a ordem de execucao das tarefas do pipeline
    is_forex_rates_available >> is_forex_currencies_file_available >> downloading_rates >> saving_rates >> creating_forex_rates_table >> forex_processing >> sending_email_notification >> sending_slack_notification
