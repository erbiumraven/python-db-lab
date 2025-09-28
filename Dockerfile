FROM python:3.11

WORKDIR /app

COPY src/ /app/
COPY assets/ /app/assets/
COPY requirements.txt /app/

RUN pip install --no-cache-dir -r requirements.txt

COPY ./init_postgres_data.sh /app/scripts/init_postgres_data.sh
RUN chmod +x /app/scripts/init_postgres_data.sh

CMD ["/app/scripts/init_postgres_data.sh"]
