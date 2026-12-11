FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
COPY wheels/ ./wheels/
RUN pip install --no-cache-dir --no-index --find-links=./wheels -r requirements.txt

COPY app/ ./app/
COPY tests/ ./tests/

EXPOSE 5000

CMD ["python", "app/app.py"]