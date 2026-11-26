FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FGC_HOST=0.0.0.0 \
    FGC_PORT=5000 \
    FGC_SEM_NAVEGADOR=1

WORKDIR /app

COPY FGC/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY FGC/ ./

RUN mkdir -p /app/uploads /app/static/capas /app/jogos_exemplo

EXPOSE 5000

CMD ["python", "app.py"]

