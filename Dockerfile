FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

COPY pyproject.toml README.md ./
COPY src ./src
COPY data ./data
RUN pip install --no-cache-dir .

# Cloud Run sets PORT
ENV PORT=8080
CMD ["sh", "-c", "uvicorn model_selection.api:app --host 0.0.0.0 --port ${PORT}"]
