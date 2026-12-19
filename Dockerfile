FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt

RUN groupadd --system app && useradd --system --gid app --create-home app

# Application files
COPY --chown=app:app app ./app
COPY --chown=app:app mcp_server ./mcp_server
COPY --chown=app:app run.py agent_cli.py .
COPY --chown=app:app tests ./tests
COPY --chown=app:app pytest.ini .

USER app

EXPOSE 8000 8001

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "run:app"]
