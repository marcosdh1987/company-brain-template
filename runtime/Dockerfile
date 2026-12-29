FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git tzdata \
    && rm -rf /var/lib/apt/lists/* && git config --system --add safe.directory /brain
WORKDIR /app
COPY runtime/mcp.txt runtime/postgres.txt runtime/web.txt ./runtime/
RUN pip install --no-cache-dir -r runtime/mcp.txt -r runtime/postgres.txt -r runtime/web.txt \
    && useradd --uid 10001 --create-home brain && install -d -o brain -g brain /state
COPY scripts/brain_runtime.py scripts/brain_workers.py scripts/brain_web.py scripts/proactive.py ./scripts/
COPY runtime/web/ ./runtime/web/
USER brain
ENV PYTHONDONTWRITEBYTECODE=1 BRAIN_ROOT=/brain BRAIN_STATE=/state BRAIN_HOST=0.0.0.0
EXPOSE 8322
CMD ["python", "scripts/brain_web.py"]
