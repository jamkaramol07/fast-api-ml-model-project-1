FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install runtime dependencies first for better Docker layer caching.
COPY pyproject.toml /app/
RUN pip install --no-cache-dir \
    boto3>=1.40.0 \
    fastapi>=0.138.0 \
    joblib>=1.5.3 \
    pandas>=3.0.3 \
    python-multipart>=0.0.32 \
    scikit-learn>=1.9.0 \
    uvicorn>=0.49.0

# Copy application code.
COPY . /app

EXPOSE 8000

# Run FastAPI app.
CMD ["uvicorn", "project_3_main:app", "--host", "0.0.0.0", "--port", "8000"]
