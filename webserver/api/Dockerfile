# api/Dockerfile: Python με FastAPI, SQLModel και τον driver PyMySQL
FROM python:3.13-slim

WORKDIR /code

# Πρώτα οι βιβλιοθήκες, ώστε το Docker να μην τις ξαναεγκαθιστά
# όταν αλλάζει μόνο ο κώδικας
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# fastapi dev: ξαναφορτώνει την εφαρμογή σε κάθε αλλαγή κώδικα (για μάθημα).
# --host 0.0.0.0: δέχεται συνδέσεις από τα άλλα containers και τον υπολογιστή.
# Για παραγωγή θα γράφαμε: fastapi run app/main.py --port 8000
CMD ["fastapi", "dev", "app/main.py", "--host", "0.0.0.0", "--port", "8000"]
