FROM python:3.11-slim

WORKDIR /app

RUN pip install poetry && poetry config virtualenvs.create false

COPY pyproject.toml poetry.lock* ./
RUN poetry install --no-interaction --no-ansi --no-root 2>/dev/null || pip install \
    fastapi uvicorn[standard] pydantic pydantic-settings \
    neo4j anthropic httpx "gql[httpx]" web3 apscheduler cachetools python-dotenv

COPY . .

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
