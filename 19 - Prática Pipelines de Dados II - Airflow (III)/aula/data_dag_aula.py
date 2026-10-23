import pprint as pp
import airflow.utils.dates
from airflow import DAG, macros
from airflow.operators.bash_operator import BashOperator
from airflow.operators.dummy_operator import DummyOperator
from datetime import datetime, timedelta

# argumentos padrao da dag
default_args = {
        "owner": "airflow", 
        "start_date": airflow.utils.dates.days_ago(10),
    }

with DAG(dag_id="data_dag", default_args=default_args, schedule_interval="@daily") as dag:

    upload = DummyOperator(task_id="upload") # representa o envio inicial dos dados

    process = BashOperator( # simula o processamento dos dados
            task_id="process",
            bash_command="echo 'processing'"
        )

    # usa o dia da execucao para decidir se a task vai falhar
    # dia par termina normalmente e dia impar retorna erro
    fail = BashOperator(
            task_id="fail",
            bash_command="""
                valid={{macros.ds_format(ds, "%Y-%m-%d", "%d")}}
                if [ $(($valid % 2)) == 1 ]; then
                        exit 1
                else
                        exit 0
                fi
            """
        )

    upload >> process >> fail # define a ordem de execucao das tasks