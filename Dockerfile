FROM python:3.11-slim

# Instala dependencias y locales
RUN apt-get update && apt-get install -y \
    libgirepository1.0-dev \
    libcairo2 \
    pkg-config \
    build-essential \
    python3-gi \
    gir1.2-gtk-3.0 \
    locales \
    && rm -rf /var/lib/apt/lists/*

# Habilita y genera el locale es_MX.UTF-8
RUN sed -i '/es_MX.UTF-8/s/^# //g' /etc/locale.gen && \
    locale-gen es_MX.UTF-8

# Establece variables de entorno para el locale
ENV LANG=es_MX.UTF-8
ENV LANGUAGE=es_MX:es
ENV LC_ALL=es_MX.UTF-8

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:5000"]

