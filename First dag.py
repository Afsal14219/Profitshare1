from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator
from datetime import datetime
import time

default_args = {
    'owner': 'Afsal',
    'start_date': datetime(2025, 9, 4),
    'end_date': datetime(2025, 9, 6),
    'email_on_failure': True,
    'email': 'afsalshafeer84@gmail.com',
    'retries': 1
}

def wait_job(n):
    time.sleep(n)

with DAG(
    dag_id='my_1st_dag',
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False
) as dag:

    start_task = PythonOperator(
        task_id='start',
        python_callable=wait_job,
        op_args=[5],  # wait for 5 seconds
    )

    mid_task = PythonOperator(
        task_id='extraction',
        python_callable=wait_job,
        op_args=[10],  # wait for 10 seconds
    )

    end_task = PythonOperator(
        task_id='completion',
        python_callable=wait_job,
        op_args=[5],  # wait for 5 seconds
    )

start_task >> mid_task >> end_task
