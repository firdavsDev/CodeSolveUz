FROM python:3.11-slim


WORKDIR /workspace

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd -m sandbox

USER sandbox

# docker build -t my-python-sandbox .
