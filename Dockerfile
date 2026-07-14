FROM apache/airflow:2.11.0-python3.12

USER root

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        git \
        curl && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

RUN mkdir -p \
        /opt/airflow/logs \
        /opt/airflow/plugins \
        /opt/airflow/dags && \
    chown -R airflow:0 /opt/airflow && \
    chmod -R g+rwX /opt/airflow

USER airflow

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt