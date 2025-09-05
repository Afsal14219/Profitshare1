import airflow
from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator
from datetime import timedelta , datetime , time

default_args = {
    'owner': 'Afsal',
    'start_date': datetime(2025,9,4),
    'end_date' : datetime(2025,9,6),
    'email_on_failure': True,
    'email' : 'afsalshafeer84@gmail.com',
    'retries':1
}

def wait_job(n):
    time.sleep(n)

with DAG (
    dag_id = 'my_1st_dag' ,
    default_args = default_args,
    schedule_interval = '@daily'
) as dag :

    start_task = EmptyOperator(
        task_id = 'Start',
        job_name = 'start',
        python_callable = wait_job(5),
        wait_for_completion = True
    )

    mid_task = EmptyOperator(
        task_id='Extraction',
        job_name='Middle_task',
        python_callable=wait_job(10),
        wait_for_completion=True
    )

    end_task = EmptyOperator(
        task_id='completion',
        job_name='Completion_task',
        python_callable=wait_job(5),
        wait_for_completion=True
    )

start_task >> mid_task >> end_task
