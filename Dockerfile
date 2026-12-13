# Backend image for AWS Lambda (also runs fine locally with `docker run -p 8000:8000`).
FROM python:3.12-slim

# AWS Lambda Web Adapter: lets this normal web server run on Lambda. Not used when run elsewhere.
COPY --from=public.ecr.aws/awsguru/aws-lambda-adapter:1.1.0 /lambda-adapter /opt/extensions/lambda-adapter

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

COPY src/mathemus/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# App code, prompt and knowledge notes (tests and data/ are left out by .dockerignore).
COPY src/ ./src/

EXPOSE 8000
CMD ["uvicorn", "main:app", "--app-dir", "src/mathemus/app", "--host", "0.0.0.0", "--port", "8000"]
