FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py worker.py build_week2_report.py ./

RUN mkdir -p data uploads outputs

EXPOSE 8000

CMD ["python", "app.py"]
