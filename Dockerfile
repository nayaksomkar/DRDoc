FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml .
COPY app/ ./app/

RUN uv sync --no-dev --frozen

EXPOSE 8000

ENTRYPOINT ["uv", "run", "python", "-m", "app.main"]
CMD ["--host", "0.0.0.0", "--port", "8000"]
