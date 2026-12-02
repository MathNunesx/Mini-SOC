import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px

# Bloco 1  -> Matheus

# Configuração da página (otimizada para desktop e mobile)
st.set_page_config(
    page_title="Mini SOC - Monitoramento de Rede",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Caminho do banco de dados SQLite gerado pelo backend
DB_NAME = "minsoc_logs.db"


def carregar_dados():
    try:
        conn = sqlite3.connect(DB_NAME)
        # Carrega os dados de tráfego e alertas do SQLite
        df_trafego = pd.read_sql_query("SELECT * FROM trafego", conn)
        df_alertas = pd.read_sql_query("SELECT * FROM alertas ORDER BY id DESC", conn)
        conn.close()
        return df_trafego, df_alertas
    except Exception as e:
        # Retorna DataFrames vazios caso o banco ainda não tenha registros
        return pd.DataFrame(columns=['id', 'hora', 'protocolo', 'tamanho']), pd.DataFrame(
            columns=['id', 'hora', 'severidade', 'evento', 'origem', 'destino'])


df_trafego, df_alertas = carregar_dados()

# Título do Dashboard
st.title("🛡️ Mini SOC - Painel de Monitoramento")
st.markdown("Monitoramento de tráfego de rede em tempo real e detecção de anomalias.")

# Barra lateral para navegação e status
st.sidebar.header("Painel de Controle")
st.sidebar.info("Status do Backend: 🟢 Ativo (Capturando via Scapy)")

pagina = st.sidebar.radio("Navegação", ["Visão Geral", "Alertas de Segurança", "Tráfego de Rede"])

if pagina == "Visão Geral":
    st.subheader("📊 Métricas Gerais da Rede")

# Bloco 2 -> Pietro

    # Cartões de Métricas no topo
    col1, col2, col3, col4 = st.columns(4)

    total_pacotes = len(df_trafego)
    total_alertas = len(df_alertas)
    ips_unicos = len(df_alertas['origem'].unique()) if not df_alertas.empty else 0

    with col1:
        st.metric("Total de Pacotes", total_pacotes)
    with col2:
        st.metric("Alertas Gerados", total_alertas)
    with col3:
        st.metric("IPs Envolvidos", ips_unicos)
    with col4:
        st.metric("Estado do Sistema", "Online", delta="Estável")

    st.markdown("---")

    if not df_trafego.empty:
        col_g1, col_g2 = st.columns(2)

        with col_g1:
            st.markdown("### Distribuição de Protocolos")
            fig_proto = px.pie(df_trafego, names='protocolo', hole=0.4,
                               color_discrete_sequence=px.colors.sequential.RdBu)
            st.plotly_chart(fig_proto, use_container_width=True)

        with col_g2:
            st.markdown("### Volume de Tráfego por Hora")
            fig_tempo = px.histogram(df_trafego, x='hora', y='tamanho', color='protocolo', barmode='group')
            st.plotly_chart(fig_tempo, use_container_width=True)
    else:
        st.info("Aguardando pacotes de rede... Certifique-se de que o `backend_app.py` está rodando e gerando tráfego.")

elif pagina == "Alertas de Segurança":
    st.subheader("🚨 Log de Alertas de Anomalias")

    if not df_alertas.empty:
        st.dataframe(df_alertas, use_container_width=True)
    else:
        st.info("Nenhum alerta de segurança registrado até o momento.")

elif pagina == "Tráfego de Rede":
    st.subheader("📦 Pacotes Capturados Recentemente")

    if not df_trafego.empty:
        st.dataframe(df_trafego.tail(100), use_container_width=True)
    else:
        st.info("Nenhum pacote capturado ainda.")

# Botão para atualizar os dados manualmente na tela
if st.sidebar.button("Atualizar Dados"):
    st.rerun()