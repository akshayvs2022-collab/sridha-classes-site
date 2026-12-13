FROM python:3.12-slim
WORKDIR /app
COPY knowledge/backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY knowledge /app/knowledge
ENV PYTHONUNBUFFERED=1
CMD ["python","-m","knowledge.backend.app.mobilization_manager"]
