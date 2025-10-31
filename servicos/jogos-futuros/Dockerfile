FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY servicos/jogos-futuros/jogos-futuros.py .

CMD ["python", "jogos-futuros.py"]