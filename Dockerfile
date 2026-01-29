# Usa uma imagem leve do Python
FROM python:3.10-slim

# Define o diretório de trabalho dentro do container
WORKDIR /app

# Instala ferramentas básicas do sistema (opcional, mas evita erros de build)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copia os requisitos e instala
COPY requirements.txt .
RUN pip3 install -r requirements.txt

# Copia o restante do código (app.py)
COPY . .

# Expõe a porta padrão do Streamlit
EXPOSE 8501

# Healthcheck para o Coolify saber se o app está vivo
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Comando para rodar o app
# O address 0.0.0.0 é CRUCIAL para funcionar em container
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]