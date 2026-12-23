# The API. The web app in web/ is deployed separately.
FROM python:3.13-slim
WORKDIR /app
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt
COPY rules rules
COPY zonara zonara
RUN useradd --no-create-home zonara
USER zonara
EXPOSE 8000
# Hosts such as Render choose the port through PORT.
CMD ["sh", "-c", "exec uvicorn zonara.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
