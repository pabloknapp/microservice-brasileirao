FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY servicos/comentarios/servico.py .

CMD ["python", "servico.py"]