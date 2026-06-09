import streamlit as st
import pandas as pd
import os
import subprocess
from fpdf import FPDF

st.set_page_config(page_title="Green Cloud Resilience", page_icon="🌍", layout="wide")

# --- NOVO: Memória de Histórico para os Gráficos ---
if 'historico_dados' not in st.session_state:
    st.session_state.historico_dados = pd.DataFrame(
        columns=['Execução', 'Algoritmo', 'Velocidade (MBps)', 'Overhead (ms)', 'SLA']
    )
    st.session_state.contador_run = 0

st.title("🌍 Painel de Simulação: Ambientes Estocásticos")
st.markdown("### Orquestração com Machine Learning & Análise de Sensibilidade")
st.markdown("---")

st.sidebar.header("🧠 Modos de Inteligência")
estrategia_nome = st.sidebar.radio(
    "Motor Algorítmico:",
    [
        "1. Baseline (Reativo Clássico)",
        "2. Séries Temporais - ARIMA (Leve, instável)",
        "3. Árvore de Decisão (Rápida, risco de overfitting)",
        "4. Random Forest (Robusta, alto custo CPU)"
    ]
)

st.sidebar.markdown("---")
st.sidebar.header("🌪️ Controladores de Sensibilidade")

ram_vm = st.sidebar.slider("Tamanho da Máquina Virtual (MB RAM)", min_value=500, max_value=5000, value=3500, step=500)

nivel_congestionamento = st.sidebar.select_slider(
    "Nível de Congestionamento (Asfixia da Rede):",
    options=["Baixo", "Médio", "Alto", "Extremo"],
    value="Médio"
)

padrao_trafego = st.sidebar.selectbox(
    "Padrão de Tráfego e Ruído:",
    ["Estável (Previsível)", "Picos Aleatórios", "Caos Total (Imprevisível)"]
)

fator_escala = 1000

estrategia_codigo = {"1": "BASELINE", "2": "ARIMA", "3": "DT", "4": "RF"}[estrategia_nome[0]]
cong_codigo = {"Baixo": "BAIXO", "Médio": "MEDIO", "Alto": "ALTO", "Extremo": "EXTREMO"}[nivel_congestionamento]
padrao_codigo = {"Estável (Previsível)": "ESTAVEL", "Picos Aleatórios": "PICOS", "Caos Total (Imprevisível)": "CAOS"}[padrao_trafego]

with open("../config.txt", "w") as f:
    f.write(f"{estrategia_codigo},{ram_vm},{cong_codigo},{padrao_codigo}")

st.sidebar.markdown("---")
if st.sidebar.button("🚀 Injetar Caos e Executar", type="primary", use_container_width=True):
    with st.spinner(f"A simular rede com congestionamento {nivel_congestionamento} no motor Java..."):
        try:
            comando = '.\\mvnw.cmd compile exec:java -Dexec.mainClass="org.example.Main"'
            resultado = subprocess.run(comando, shell=True, cwd="..", capture_output=True, text=True, check=True)

            with open("../logs_auditoria.txt", "w", encoding="utf-8") as f:
                f.write(resultado.stdout)

        except subprocess.CalledProcessError as e:
            st.error("🚨 ERRO FATAL NO JAVA. Verifica o Main.java.")
            st.code(e.stdout + "\n" + e.stderr)
            st.stop()

caminho_csv = "../resultados.csv"
if os.path.exists(caminho_csv):
    df = pd.read_csv(caminho_csv)
    tempo_exec = float(df['TempoExecucao'].iloc[0])
    energia_base = float(df['EnergiaDesperdicada'].iloc[0])
    status_sla = str(df['StatusSLA'].iloc[0]).strip()
    estrategia_java = str(df['Estrategia'].iloc[0]).strip()
    migracoes = int(df['MigrationCount'].iloc[0])
    overhead_rede = float(df['NetworkOverhead'].iloc[0])
    downtime = float(df['Downtime'].iloc[0])
    overhead_cpu = float(df['OverheadAlgoritmoMs'].iloc[0])
    falsos_positivos = int(df['FalsosPositivos'].iloc[0])
    vel_rede = float(df['VelocidadeRede'].iloc[0])

    energia_kwh = (energia_base * fator_escala) / 3600000
    custo_total_euros = energia_kwh * 0.15
    emissoes_co2_kg = energia_kwh * 0.200
    tempo_resposta_ms = (downtime * 1000) + overhead_cpu

    # --- NOVO: Gravar dados no histórico para os gráficos ---
    if st.session_state.contador_run == 0 or st.session_state.historico_dados.iloc[-1]['Velocidade (MBps)'] != vel_rede:
        st.session_state.contador_run += 1
        nova_linha = pd.DataFrame({
            'Execução': [f"Run {st.session_state.contador_run}\n({estrategia_java})"],
            'Algoritmo': [estrategia_java],
            'Velocidade (MBps)': [vel_rede],
            'Overhead (ms)': [overhead_cpu],
            'SLA': [1 if status_sla == "SUCCESS" else 0]
        })
        st.session_state.historico_dados = pd.concat([st.session_state.historico_dados, nova_linha], ignore_index=True)

    st.subheader("🔬 Análise de Sensibilidade (Métricas Avançadas)")
    colX, colY, colZ = st.columns(3)
    colX.metric("Overhead Computacional", f"{overhead_cpu:.1f} ms", delta="Custo de CPU da IA", delta_color="inverse")
    colY.metric("Migrações Desnecessárias", f"{falsos_positivos}", delta="Falsos Positivos" if falsos_positivos > 0 else "Precisão Máxima", delta_color="inverse" if falsos_positivos > 0 else "normal")
    colZ.metric("Tempo Médio de Resposta", f"{tempo_resposta_ms:.1f} ms", delta="Reação da IA + Downtime", delta_color="inverse")

    st.markdown("---")
    st.subheader(f"📊 Métricas Operacionais e Infraestrutura")

    colA, colB, colC, colD = st.columns(4)
    colA.metric("Hora da Explosão", f"{tempo_exec:.2f} s")
    colB.metric("Contagem de Migrações", f"{migracoes}")
    colC.metric("Utilização da Rede", f"{overhead_rede:.0f} MB")
    colD.metric("Velocidade Efetiva", f"{vel_rede:.0f} MBps", delta=f"Congestionamento {nivel_congestionamento}", delta_color="off")

    st.markdown("---")

    # --- NOVO: ZONA DOS GRÁFICOS VISUAIS ---
    st.subheader("📈 Visualização do Ambiente Estocástico e Algoritmos")

    if not st.session_state.historico_dados.empty:
        colG1, colG2 = st.columns(2)

        with colG1:
            st.markdown("**Oscilação da Rede (Caos Injetado)**")
            st.caption("Prova visual da variabilidade e ruído de tráfego.")
            df_rede = st.session_state.historico_dados.set_index('Execução')['Velocidade (MBps)']
            st.line_chart(df_rede, color="#1f77b4")

        with colG2:
            st.markdown("**Custo Computacional vs. Eficiência**")
            st.caption("Comparação do 'Overhead' da IA em cada execução.")
            df_cpu = st.session_state.historico_dados.set_index('Execução')['Overhead (ms)']
            st.bar_chart(df_cpu, color="#ff4b4b")

    st.markdown("---")
    st.subheader("🌱 Impacto GreenOps e FinOps")
    colE, colF, colG = st.columns(3)
    colE.metric("Energia Consumida", f"{energia_kwh:.4f} kWh")
    colF.metric("Custos Operacionais", f"€ {custo_total_euros:.2f}")
    colG.metric("Pegada de Carbono", f"{emissoes_co2_kg:.2f} kg CO2")

    st.markdown("---")

    if status_sla == "SUCCESS":
        st.success(f"✅ **RESILIÊNCIA COMPROVADA:** O algoritmo superou o Nível de Congestionamento '{nivel_congestionamento}' e salvou a VM!")
    else:
        if estrategia_java == "DT" and padrao_codigo in ["PICOS", "CAOS"]:
            st.error(f"💥 **FALHA (OVERFITTING):** A Árvore de Decisão não soube interpretar o padrão '{padrao_trafego}'. Falha crítica!")
        elif vel_rede < (ram_vm / 5.0):
            st.error(f"⚠️ **FALHA FÍSICA INEVITÁVEL:** Congestionamento extremo ({vel_rede:.0f} MBps). A IA calculou bem, mas a física impediu o salvamento.")
        else:
            st.error(f"💥 **FALHA NO SLA:** O modelo sucumbiu à imprevisibilidade do sistema.")

    def gerar_pdf_cientifico():
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 15)
        pdf.cell(200, 10, txt="Relatorio de Analise de Sensibilidade - Green Cloud", ln=True, align='C')
        pdf.set_font("Arial", size=10)
        pdf.cell(200, 10, txt="Documento de auditoria estocastica gerado automaticamente.", ln=True, align='C')
        pdf.ln(5)

        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="1. Variaveis Estocasticas (Ambiente Fisico):", ln=True)
        pdf.set_font("Arial", size=11)
        pdf.cell(200, 8, txt=f"- Nivel de Congestionamento Injetado: {nivel_congestionamento}", ln=True)
        pdf.cell(200, 8, txt=f"- Padrao de Ruido/Trafego: {padrao_trafego}", ln=True)
        pdf.cell(200, 8, txt=f"- Velocidade Efetiva da Rede (Apos Ruido): {vel_rede:.0f} MBps", ln=True)
        pdf.cell(200, 8, txt=f"- Tempo da Falha de Hardware (Momento da Explosao): {tempo_exec:.2f} s", ln=True)
        pdf.ln(5)

        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="2. Desempenho do Algoritmo de Inteligencia Artificial:", ln=True)
        pdf.set_font("Arial", size=11)
        pdf.cell(200, 8, txt=f"- Motor IA Selecionado: {estrategia_java}", ln=True)
        pdf.cell(200, 8, txt=f"- Overhead Computacional (Tempo de Processamento): {overhead_cpu:.1f} ms", ln=True)
        pdf.cell(200, 8, txt=f"- Migracoes Desnecessarias (Falsos Positivos): {falsos_positivos}", ln=True)
        pdf.cell(200, 8, txt=f"- Tempo Medio de Resposta: {tempo_resposta_ms:.1f} ms", ln=True)
        pdf.cell(200, 8, txt=f"- Status Final do SLA: {status_sla}", ln=True)
        pdf.ln(5)

        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt="3. Metricas Operacionais e FinOps (Scale: 1000 Hosts):", ln=True)
        pdf.set_font("Arial", size=11)
        pdf.cell(200, 8, txt=f"- Utilizacao Total da Rede: {overhead_rede:.0f} MB", ln=True)
        pdf.cell(200, 8, txt=f"- Energia Total Consumida: {energia_kwh:.4f} kWh", ln=True)
        pdf.cell(200, 8, txt=f"- Custos Operacionais Estimados: EUR {custo_total_euros:.2f}", ln=True)
        pdf.cell(200, 8, txt=f"- Pegada de Carbono (CO2): {emissoes_co2_kg:.2f} kg", ln=True)

        pdf.output("../Relatorio_Sensibilidade.pdf")

    gerar_pdf_cientifico()

    st.markdown("### 📄 Exportar Relatório Científico")
    with open("../Relatorio_Sensibilidade.pdf", "rb") as pdf_file:
        st.download_button(
            label="📥 Descarregar Relatório de Sensibilidade (PDF)",
            data=pdf_file,
            file_name=f"Relatorio_{estrategia_java}_{nivel_congestionamento}.pdf",
            mime="application/pdf",
            type="primary"
        )

    st.markdown("### 🕵️ Auditoria de Investigação (Caixa Negra)")
    caminho_logs = "../logs_auditoria.txt"
    if os.path.exists(caminho_logs):
        with open(caminho_logs, "r", encoding="utf-8") as f:
            logs_texto = f.read()
        with st.expander("Ver Logs do Comportamento Algorítmico"):
            st.code(logs_texto, language="bash")
else:
    st.info("👋 Laboratório pronto. Ajusta as variáveis de stress e clica em Injetar Caos.")