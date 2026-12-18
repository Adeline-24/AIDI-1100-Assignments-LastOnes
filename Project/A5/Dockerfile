FROM python:3.12-slim

WORKDIR /app

COPY Project/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY Project/src/ Project/src/
COPY Project/artifacts/selected_random_forest.joblib Project/artifacts/
COPY Project/artifacts/selected_random_forest.metadata.json Project/artifacts/
COPY Project/data/processed/pluto_lots_24v2.csv Project/data/processed/pluto_lots_24v2.csv

EXPOSE 8000

CMD ["uvicorn", "Project.src.api:app", "--host", "0.0.0.0", "--port", "8000"]
