import airflow
from airflow import models, settings
from airflow.contrib.auth.backends.password_auth import PasswordUser
user = PasswordUser(models.User())# cria um novo usuario do airflow
user.username = 'admin' # define os dados de acesso do usuario
user.email = 'admin@airflow.com'
user.password = 'admin'
session = settings.Session() # salva o usuario no banco
session.add(user)
session.commit()
session.close()
exit()