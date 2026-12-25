FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN groupadd --system app && useradd --system --gid app app
WORKDIR /app
COPY pyproject.toml README.md ./
COPY data_contracts/ ./data_contracts/
COPY sample_data/ ./sample_data/
RUN mkdir -p /app/artifacts && chown -R app:app /app
USER app
ENTRYPOINT ["python", "-m", "data_contracts.cli"]
CMD ["validate", "--contract", "sample_data/orders_contract.json", "--data", "sample_data/orders_valid.csv"]
