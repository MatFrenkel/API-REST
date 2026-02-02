FROM python:3.12-slim AS requirements-stage

WORKDIR /tmp
COPY ./pyproject.toml /tmp/

FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copiamos el proyecto completo (incluye README.md)
COPY . /app

# Instalamos deps desde pyproject (incluye extras dev)
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir .[dev]

# Create a non-root user
RUN addgroup --system app && adduser --system --group app
USER app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
