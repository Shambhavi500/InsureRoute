FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run as an unprivileged user; models/ stays writable for the retrain fallback
RUN useradd --create-home --uid 10001 app && chown -R app /app/backend/models
USER app

# Cloud Run expects the app to listen on port 8080
CMD ["uvicorn", "backend.api:app", "--host", "0.0.0.0", "--port", "8080"]
