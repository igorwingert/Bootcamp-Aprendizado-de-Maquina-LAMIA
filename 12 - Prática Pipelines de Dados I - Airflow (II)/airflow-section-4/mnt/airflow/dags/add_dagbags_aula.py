# Script to add new DAGs folders using
# the class DagBag
# Paths must be absolute

"""import os
from airflow.models import DagBag

# define os diretorios que serao carregados pelo dagbag
dags_dirs = [
                '/usr/local/airflow/project_a', 
                '/usr/local/airflow/project_b'
            ]

# carrega as dags encontradas em cada diretorio
for dir in dags_dirs:
   dag_bag = DagBag(os.path.expanduser(dir))

   if dag_bag:
      for dag_id, dag in dag_bag.dags.items():
         globals()[dag_id] = dag"""

# comentado dnv pra n dar problema
