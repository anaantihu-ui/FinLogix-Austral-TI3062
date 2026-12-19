FROM python:3.12-alpine
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && adduser -D -u 10001 api
COPY app.py .
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=4s CMD wget -qO- http://127.0.0.1:8000/health || exit 1
CMD ["gunicorn","--bind=0.0.0.0:8000","--workers=2","--worker-tmp-dir=/tmp","app:app"]
