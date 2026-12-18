FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src

ENV PYTHONPATH=/app/src
ENV HEALTHWATCH_RESULTS=/data/results.jsonl

RUN useradd --create-home --uid 1000 appuser \
    && mkdir /data \
    && chown appuser /data
USER appuser

EXPOSE 8000

CMD ["uvicorn", "healthwatch.api:app", "--host", "0.0.0.0", "--port", "8000"]