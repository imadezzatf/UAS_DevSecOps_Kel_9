FROM python:3.12-slim AS build
COPY app/requirements.lock .
RUN pip install --no-cache-dir --prefix=/install --only-binary :all: --require-hashes -r requirements.lock

FROM python:3.12-slim
COPY --from=build /install /usr/local
WORKDIR /app
COPY app/ .
RUN SECRET_KEY=build-only python manage.py collectstatic --noinput
RUN useradd -r -m appuser
USER appuser
EXPOSE 8000
CMD ["gunicorn", "config.wsgi", "--bind", "0.0.0.0:8000"]
