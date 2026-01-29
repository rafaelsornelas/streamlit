import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# ==========================================
# 1. CONFIGURAÇÃO E SIMULAÇÃO DO BANCO DE DADOS
# ==========================================
# Na versão final, isso virá do seu PocketBase/PostgreSQL
st.set_page_config(page_title="Sistema FGC Expertise", layout="wide")

# Simulando a configuração que a Aline faria para cada cliente
CONFIG_CLIENTES = {
    "gabriela": {
        "nome_fantasia": "Clínica Gabriela Sanches",
        "senha": "123",
        "campos": [
            {"label": "Nome do Paciente", "tipo": "texto", "chave": "cliente"},
            {"label": "Procedimento", "tipo": "lista", "opcoes": ["Botox", "Preenchimento", "Bioestimulador", "Peeling"], "chave": "servico"},
            {"label": "Valor (R$)", "tipo": "moeda", "chave": "valor"},
            {"label": "Forma de Pagamento", "tipo": "lista", "opcoes": ["Pix", "Crédito", "Débito", "Dinheiro"], "chave": "pgto"}
        ]
    },
    "loja": {
        "nome_fantasia": "Loja de Roupas Exemplo",
        "senha": "123",
        "campos": [
            {"label": "Código do Produto", "tipo": "texto", "chave": "sku"},
            {"label": "Categoria", "tipo": "lista", "opcoes": ["Camiseta", "Calça", "Acessório"], "chave": "categoria"},
            {"label": "Quantidade", "tipo": "numero", "chave": "qtd"},
            {"label": "Valor Total", "tipo": "moeda", "chave": "valor"}
        ]
    }
}

# Inicializando sessão para guardar os dados (na memória, só para teste)
if "dados_salvos" not in st.session_state:
    st.session_state["dados_salvos"] = []
if "usuario_logado" not in st.session_state:
    st.session_state["usuario_logado"] = None

# ==========================================
# 2. SISTEMA DE LOGIN
# ==========================================
def tela_login():
    col1, col2, col3 = st.columns([1,1,1])
    with col2:
        st.title("🔐 Acesso FGC")
        usuario = st.text_input("Usuário")
        senha = st.text_input("Senha", type="password")
        
        if st.button("Entrar"):
            if usuario in CONFIG_CLIENTES and CONFIG_CLIENTES[usuario]["senha"] == senha:
                st.session_state["usuario_logado"] = usuario
                st.rerun()
            else:
                st.error("Usuário ou senha incorretos")
        
        st.info("Teste com usuário: **gabriela** ou **loja** (senha: 123)")

# ==========================================
# 3. TELA PRINCIPAL (SaaS Dinâmico)
# ==========================================
def tela_sistema():
    user_id = st.session_state["usuario_logado"]
    config = CONFIG_CLIENTES[user_id]
    
    # Sidebar - Menu
    with st.sidebar:
        st.header(f"Olá, {config['nome_fantasia']}")
        menu = st.radio("Menu", ["Lançar Venda", "Dashboard", "Configurações"])
        if st.button("Sair"):
            st.session_state["usuario_logado"] = None
            st.rerun()

    # --- ABA 1: LANÇAMENTO DINÂMICO ---
    if menu == "Lançar Venda":
        st.subheader("📝 Novo Lançamento")
        st.caption("Preencha os dados abaixo para alimentar seu dashboard.")
        
        with st.form("form_lancamento"):
            dados_input = {"data": datetime.now(), "empresa": user_id}
            
            # O "Pulo do Gato": Criação automática dos campos baseada na config
            cols = st.columns(2)
            for i, campo in enumerate(config["campos"]):
                c = cols[i % 2] # Alterna colunas
                
                if campo["tipo"] == "texto":
                    dados_input[campo["chave"]] = c.text_input(campo["label"])
                elif campo["tipo"] == "numero":
                    dados_input[campo["chave"]] = c.number_input(campo["label"], step=1)
                elif campo["tipo"] == "moeda":
                    dados_input[campo["chave"]] = c.number_input(campo["label"], min_value=0.0, format="%.2f")
                elif campo["tipo"] == "lista":
                    dados_input[campo["chave"]] = c.selectbox(campo["label"], campo["opcoes"])
            
            submitted = st.form_submit_button("💾 Salvar Lançamento")
            
            if submitted:
                # Aqui você enviaria para o Banco de Dados (PocketBase/Postgres)
                st.session_state["dados_salvos"].append(dados_input)
                st.success("Lançamento salvo com sucesso!")

    # --- ABA 2: DASHBOARD AUTOMÁTICO ---
    elif menu == "Dashboard":
        st.subheader("📊 Seus Resultados")
        
        # Filtra dados apenas dessa empresa
        df = pd.DataFrame(st.session_state["dados_salvos"])
        
        if not df.empty:
            df = df[df["empresa"] == user_id]
        
        if df.empty:
            st.warning("Nenhum dado lançado ainda. Vá em 'Lançar Venda' e faça um teste!")
        else:
            # Métricas Gerais
            col1, col2, col3 = st.columns(3)
            total_vendas = df["valor"].sum() if "valor" in df.columns else 0
            qtd_vendas = len(df)
            ticket_medio = total_vendas / qtd_vendas if qtd_vendas > 0 else 0
            
            col1.metric("Faturamento Total", f"R$ {total_vendas:,.2f}")
            col2.metric("Vendas Realizadas", qtd_vendas)
            col3.metric("Ticket Médio", f"R$ {ticket_medio:,.2f}")
            
            st.divider()
            
            # Gráficos Dinâmicos
            c1, c2 = st.columns(2)
            
            # Se tiver campo "servico" ou "categoria", faz gráfico de pizza
            col_categoria = "servico" if "servico" in df.columns else "categoria" if "categoria" in df.columns else None
            
            if col_categoria:
                fig_pizza = px.pie(df, names=col_categoria, values="valor", title=f"Faturamento por {col_categoria.capitalize()}")
                c1.plotly_chart(fig_pizza, use_container_width=True)
            
            # Gráfico de Evolução (simples)
            fig_barras = px.bar(df, x=df.index, y="valor", title="Vendas por Lançamento")
            c2.plotly_chart(fig_barras, use_container_width=True)
            
            # Tabela de Dados
            st.dataframe(df)

    elif menu == "Configurações":
        st.write("Aqui a Aline poderia ajustar parâmetros da conta.")

# ==========================================
# 4. CONTROLE DE FLUXO
# ==========================================
if st.session_state["usuario_logado"] is None:
    tela_login()
else:
    tela_sistema()