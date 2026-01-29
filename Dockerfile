# Usa uma versão ESTÁVEL do Debian (Bookworm) para evitar erros de pacote
FROM python:3.10-slim-bookworm

# Define o diretório de trabalho
WORKDIR /app

# Instala apenas o essencial (curl para healthcheck e build-essential para compilar libs se precisar)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copia e instala os requisitos
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Copia o código
COPY . .

# Expõe a porta
EXPOSE 8501

# Healthcheck ajustado
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Comando de execução
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]