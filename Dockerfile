FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN pip install --no-cache-dir -e .

EXPOSE 8080

# Default: run whatever EXECUTION_MODE dictates (crawler / reporter / api).
# Can be overridden with an explicit command: crawl, score, report, serve
ENTRYPOINT ["python", "-m", "sre_readiness"]
