"""EcoPrato IA — estrutura inicial da aplicação web (Pessoa 5)

Instalação local:
    python -m pip install streamlit pandas
Execução:
    streamlit run EcoPrato_App_Starter_Pessoa5.py

A tela de previsão é apenas uma estrutura. Ela NÃO prevê nada até a integração
com o modelo treinado pela Pessoa 3.
"""

from pathlib import Path
from datetime import date, datetime
import pandas as pd
import streamlit as st

ARQUIVO_DADOS = "registros_eco_prato.csv"
SEPARADOR = ";"

COLUNAS = [
    "registro_id", "data", "turno", "tipo_refeicao", "cardapio",
    "refeicoes_previstas", "refeicoes_servidas", "alimentos_preparados_kg",
    "sobras_nao_servidas_kg", "metodo_sobras_nao_servidas",
    "restos_pratos_kg", "metodo_restos_pratos", "perdas_preparo_kg",
    "metodo_perdas_preparo", "motivo_principal_sobras", "observacoes"
]

# Valores internos (usados no CSV e no modelo). NÃO altere.
TURNOS = ["manha", "tarde", "noite", "outro"]
TIPOS_REFEICAO = ["cafe_da_manha", "lanche", "almoco", "jantar", "outro"]
METODOS_PESO = ["balanca", "estimativa", "nao_medido"]
MOTIVOS = [
    "nao_avaliado", "demanda_menor_que_prevista", "baixa_aceitacao_cardapio",
    "porcoes_maiores_que_consumo", "alteracao_numero_refeicoes",
    "problema_qualidade_preparo", "atraso_ou_interrupcao_servico",
    "producao_excedente", "outro"
]

# Rótulos bonitos, apenas para exibição na tela.
ROTULOS = {
    "manha": "Manhã", "tarde": "Tarde", "noite": "Noite", "outro": "Outro",
    "cafe_da_manha": "Café da manhã", "lanche": "Lanche",
    "almoco": "Almoço", "jantar": "Jantar",
    "balanca": "Balança", "estimativa": "Estimativa", "nao_medido": "Não medido",
    "nao_avaliado": "Não avaliado",
    "demanda_menor_que_prevista": "Demanda menor que a prevista",
    "baixa_aceitacao_cardapio": "Baixa aceitação do cardápio",
    "porcoes_maiores_que_consumo": "Porções maiores que o consumo",
    "alteracao_numero_refeicoes": "Alteração no número de refeições",
    "problema_qualidade_preparo": "Problema de qualidade no preparo",
    "atraso_ou_interrupcao_servico": "Atraso ou interrupção do serviço",
    "producao_excedente": "Produção excedente",
}


def bonito(valor: str) -> str:
    return ROTULOS.get(valor, str(valor).replace("_", " ").capitalize())


PAGINAS = {
    "Início": "Início",
    "Registrar refeição": "Registrar refeição",
    "Previsão de sobras": "Previsão de sobras",
    "Histórico e indicadores": "Histórico e indicadores",
}

ARQUIVO_MODELO = "modelo_sobras.joblib"
ARQUIVO_MODELO_JSON = "modelo_sobras.json"
DIAS_SEMANA = [
    "segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
    "sexta-feira", "sábado", "domingo",
]

st.set_page_config(page_title="EcoPrato IA", page_icon="🌱", layout="wide")

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;700&display=swap');

.stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp button, .stApp input, .stApp textarea, .stApp li {
    font-family: 'Nunito', sans-serif;
}

/* Fundo da página em degradê suave */
.stApp {
    background: linear-gradient(180deg, #E4F2DF 0%, #F7FBF4 40%, #F7FBF4 100%);
}

/* Conteúdo com largura confortável em telas grandes */
.block-container { max-width: 1100px; padding-top: 2.5rem; padding-bottom: 4rem; }

/* Título principal */
h1 { font-weight: 800 !important; letter-spacing: -0.5px; }

/* Cartões (containers com borda) */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
    border-color: rgba(42, 140, 65, 0.30);
    background: #FFFFFF;
}

/* Métricas */
div[data-testid="stMetricValue"] { font-weight: 800; color: #2A8C41; }
div[data-testid="stMetricLabel"] p { opacity: 0.8; }

/* Botões */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    border-radius: 12px; font-weight: 700; padding: 0.55rem 1.2rem;
}

/* Selects e campos arredondados */
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div { border-radius: 10px; }

/* Faixa de boas-vindas */
.hero {
    padding: 1.4rem 1.6rem; border-radius: 18px; margin-bottom: 1.2rem;
    background: linear-gradient(135deg, #DDF0D8, #F1F9EE);
    border: 1px solid rgba(42, 140, 65, 0.30);
}
.hero p { margin: 0; font-size: 1.05rem; opacity: 0.92; }

/* Selo de protótipo */
.selo {
    display: inline-block; padding: 0.2rem 0.75rem; border-radius: 999px;
    background: #FFF1CC; color: #7A5200;
    font-size: 0.8rem; font-weight: 700; margin-top: 0.8rem;
}

/* Barra lateral com identidade própria */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #DCEED6 0%, #EAF4E6 100%);
    border-right: 1px solid rgba(42, 140, 65, 0.20);
}
section[data-testid="stSidebar"] label:has(input:checked) {
    background: rgba(42, 140, 65, 0.14);
    border-radius: 8px;
    font-weight: 700;
}

/* Cartões reagem ao passar o mouse */
div[data-testid="stVerticalBlockBorderWrapper"] {
    box-shadow: 0 1px 3px rgba(30, 43, 31, 0.06);
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(42, 140, 65, 0.55);
    box-shadow: 0 4px 14px rgba(30, 43, 31, 0.10);
}

/* Títulos: Poppins, com subtítulos em degradê */
h1, h2, h3 { font-family: 'Poppins', 'Nunito', sans-serif !important; }
h1 { color: #1F6B32; }
h2 {
    background: linear-gradient(90deg, #1F6B32, #4CB86A);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}
h3, h4 { color: #1E2B1F; }

/* Métricas com faixa lateral e fundo em degradê */
div[data-testid="stMetric"] {
    border-left: 4px solid #2A8C41;
    padding: 10px 14px;
    border-radius: 12px;
    background: linear-gradient(135deg, #FFFFFF, #EEF7EA);
}

/* Campos com borda verde ao clicar */
div[data-baseweb="input"]:focus-within > div,
div[data-baseweb="select"]:focus-within > div,
div[data-baseweb="textarea"]:focus-within > div {
    border-color: #2A8C41 !important;
    box-shadow: 0 0 0 3px rgba(42, 140, 65, 0.18);
}

/* Tabela do histórico arredondada */
div[data-testid="stDataFrame"] {
    border-radius: 12px; overflow: hidden;
    border: 1px solid rgba(42, 140, 65, 0.25);
}

/* Mensagens de sucesso, erro e aviso */
div[data-testid="stAlert"] { border-radius: 12px; }

/* Animação de entrada */
@keyframes subir { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
.block-container { animation: subir 0.35s ease; }

/* Botão principal em degradê e com efeito suave */
.stFormSubmitButton > button[kind="primary"], .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #34A853, #1F7A36);
    border: none; color: #FFFFFF;
}
.stFormSubmitButton > button[kind="primary"], .stButton > button[kind="primary"] {
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.stFormSubmitButton > button[kind="primary"]:hover, .stButton > button[kind="primary"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(42, 140, 65, 0.30);
}

/* Campos numéricos sem os botões + e - (basta clicar e digitar) */
div[data-testid="stNumberInput"] button,
div[data-testid="stNumberInputStepUp"],
div[data-testid="stNumberInputStepDown"] { display: none !important; }

/* Cabeçalho transparente e rodapé escondido */
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }

/* Celular */
@media (max-width: 640px) {
    .block-container { padding: 1.2rem 0.9rem; }
    h1 { font-size: 1.8rem !important; }
}

/* Impressão: esconde menu lateral e cabeçalho */
@media print {
    section[data-testid="stSidebar"], header { display: none; }
}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_resource
def carregar_modelo():
    """Carrega o modelo de previsão. Devolve (pacote, erro).

    Aceita dois formatos: modelo_sobras.joblib (pipeline do scikit-learn salvo no
    notebook) ou modelo_sobras.json (modelo linear simples, sem dependências).
    """
    caminho_joblib = Path(ARQUIVO_MODELO)
    caminho_json = Path(ARQUIVO_MODELO_JSON)
    try:
        if caminho_joblib.exists():
            import joblib
            return joblib.load(caminho_joblib), None
        if caminho_json.exists():
            import json
            return json.loads(caminho_json.read_text(encoding="utf-8")), None
    except Exception as erro:  # versão diferente do scikit-learn, arquivo corrompido etc.
        return None, str(erro)
    return None, None


def prever_com_modelo(pacote: dict, entrada: pd.DataFrame) -> float:
    if "modelo" in pacote:
        valor = float(pacote["modelo"].predict(entrada)[0])
    else:
        linha = entrada.iloc[0]
        valor = float(pacote["intercept"]) + sum(
            float(c) * float(linha[col]) for c, col in zip(pacote["coef"], pacote["colunas"])
        )
    return max(0.0, valor)


def carregar_dados() -> pd.DataFrame:
    caminho = Path(ARQUIVO_DADOS)
    if not caminho.exists() or caminho.stat().st_size == 0:
        return pd.DataFrame(columns=COLUNAS)
    try:
        df = pd.read_csv(caminho, sep=SEPARADOR, encoding="utf-8-sig")
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError):
        st.warning("Não foi possível ler o arquivo de registros. Confira o CSV.")
        return pd.DataFrame(columns=COLUNAS)
    for coluna in COLUNAS:
        if coluna not in df.columns:
            df[coluna] = pd.NA
    return df[COLUNAS]


def salvar_registro(registro: dict) -> None:
    df = carregar_dados()
    atualizado = pd.concat([df, pd.DataFrame([registro])], ignore_index=True)
    atualizado.to_csv(ARQUIVO_DADOS, sep=SEPARADOR, index=False, encoding="utf-8-sig")


def campo_peso(rotulo: str, chave: str) -> tuple[float | None, str]:
    metodo = st.selectbox(
        f"Como o peso de {rotulo} foi obtido?",
        METODOS_PESO,
        index=2,
        format_func=bonito,
        key=f"metodo_{chave}",
    )
    if metodo == "nao_medido":
        st.caption("O peso será registrado como ausente, não como zero.")
        return None, metodo
    peso = st.number_input(
        f"Peso de {rotulo} (kg)", min_value=0.0, value=0.0,
        step=0.1, format="%.2f", key=f"peso_{chave}"
    )
    return float(peso), metodo


def formatar_kg(serie: pd.Series) -> str:
    return f"{serie.sum(min_count=1):.2f}" if serie.notna().any() else "—"


def cabecalho():
    st.title("🌱 EcoPrato IA")
    st.caption("Registro e análise do desperdício de alimentos na escola")


df = carregar_dados()

pagina = st.sidebar.radio(
    "Navegação",
    list(PAGINAS.keys()),
    format_func=lambda x: PAGINAS[x],
)

cabecalho()

# ------------------------------------------------------------------ INÍCIO
if pagina == "Início":
    st.markdown(
        """
<div class="hero">
  <p>O <b>EcoPrato IA</b> organiza os registros das refeições e, após a integração
  com o modelo treinado, ajudará a estimar sobras de alimentos não servidos.</p>
  <span class="selo">Protótipo escolar</span>
</div>
""",
        unsafe_allow_html=True,
    )

    st.subheader("Painel do projeto")
    total = len(df)
    if not df.empty:
        pesos = pd.to_numeric(df["sobras_nao_servidas_kg"], errors="coerce")
        com_peso = int(pesos.notna().sum())
        ultimo = str(df["data"].dropna().iloc[-1]) if df["data"].notna().any() else "—"
    else:
        com_peso, ultimo = 0, "—"

    a, b, c = st.columns(3)
    with a:
        with st.container(border=True):
            st.metric("Registros salvos", total)
    with b:
        with st.container(border=True):
            st.metric("Registros com peso de sobras", com_peso)
    with c:
        with st.container(border=True):
            st.metric("Último registro", ultimo)

    st.subheader("Como funciona")
    p1, p2, p3 = st.columns(3)
    with p1:
        with st.container(border=True):
            st.markdown("### 1. Registre")
            st.write("Anote as refeições servidas e os pesos medidos.")
    with p2:
        with st.container(border=True):
            st.markdown("### 2. Acompanhe")
            st.write("Veja o histórico e os indicadores de desperdício.")
    with p3:
        with st.container(border=True):
            st.markdown("### 3. Preveja")
            st.write("Receba estimativas de sobras antes do serviço.")

    st.caption("A previsão ainda não está conectada ao modelo real.")

# ------------------------------------------------------ REGISTRAR REFEIÇÃO
elif pagina == "Registrar refeição":
    st.subheader("Registrar uma refeição já realizada")
    st.caption(
        "Preencha os pesos medidos. Se não houve medição, selecione “Não medido”; "
        "não use zero como substituto."
    )

    # Obs.: sem st.form, para que os campos de peso apareçam/sumam
    # imediatamente conforme o método escolhido.
    with st.container(border=True):
        st.markdown("#### Identificação")
        c1, c2, c3 = st.columns(3)
        with c1:
            data_servico = st.date_input("Data do serviço", value=date.today())
        with c2:
            turno = st.selectbox("Turno", TURNOS, format_func=bonito)
        with c3:
            tipo = st.selectbox("Tipo de refeição", TIPOS_REFEICAO, format_func=bonito)
        cardapio = st.text_input("Cardápio", placeholder="Ex.: arroz, feijão e frango")

    with st.container(border=True):
        st.markdown("#### Quantidades")
        q1, q2 = st.columns(2)
        with q1:
            previstas = st.number_input("Refeições previstas", min_value=0, value=0, step=1)
        with q2:
            servidas = st.number_input("Refeições servidas", min_value=0, value=0, step=1)

    with st.container(border=True):
        st.markdown("#### Pesos medidos")
        if st.checkbox("Peso dos alimentos preparados foi registrado?"):
            preparados = st.number_input(
                "Alimentos preparados (kg)", min_value=0.0, value=0.0, step=0.1
            )
        else:
            preparados = None
        w1, w2, w3 = st.columns(3)
        with w1:
            sobras, metodo_sobras = campo_peso("sobras não servidas", "sobras")
        with w2:
            restos, metodo_restos = campo_peso("restos de pratos", "restos")
        with w3:
            perdas, metodo_perdas = campo_peso("perdas no preparo", "perdas")

    with st.container(border=True):
        st.markdown("#### Observações")
        motivo = st.selectbox(
            "Motivo principal observado (opcional)", MOTIVOS, format_func=bonito
        )
        observacoes = st.text_area(
            "Observações sem dados pessoais", placeholder="Ex.: mudança de cardápio"
        )

    enviado = st.button("Salvar registro", type="primary", use_container_width=True)

    if enviado:
        if not cardapio.strip():
            st.error("Preencha o cardápio antes de salvar.")
        elif int(previstas) <= 0:
            st.error("Informe a quantidade de refeições previstas.")
        else:
            registro = {
                "registro_id": f"R{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                "data": data_servico.isoformat(),
                "turno": turno,
                "tipo_refeicao": tipo,
                "cardapio": cardapio.strip(),
                "refeicoes_previstas": int(previstas),
                "refeicoes_servidas": int(servidas),
                "alimentos_preparados_kg": preparados,
                "sobras_nao_servidas_kg": sobras,
                "metodo_sobras_nao_servidas": metodo_sobras,
                "restos_pratos_kg": restos,
                "metodo_restos_pratos": metodo_restos,
                "perdas_preparo_kg": perdas,
                "metodo_perdas_preparo": metodo_perdas,
                "motivo_principal_sobras": motivo,
                "observacoes": observacoes.strip()
            }
            salvar_registro(registro)
            st.success("Registro salvo com sucesso! ")
            st.caption(
                "Os dados ficam em registros_eco_prato.csv. Confirme periodicamente "
                "o arquivo e mantenha uma cópia de segurança dos registros."
            )

# ------------------------------------------------------ PREVISÃO DE SOBRAS
elif pagina == "Previsão de sobras":
    st.subheader("Prever sobras antes do serviço")
    st.caption("A previsão deve usar somente informações conhecidas antes da refeição.")

    with st.container(border=True):
        with st.form("form_previsao", border=False):
            p1, p2, p3 = st.columns(3)
            with p1:
                data_prevista = st.date_input("Data da refeição", value=date.today(), key="prev_data")
            with p2:
                turno_previsto = st.selectbox("Turno", TURNOS, format_func=bonito, key="prev_turno")
            with p3:
                tipo_previsto = st.selectbox(
                    "Tipo de refeição", TIPOS_REFEICAO, format_func=bonito, key="prev_tipo"
                )
            cardapio_previsto = st.text_input(
                "Cardápio planejado", placeholder="Ex.: arroz, feijão e frango", key="prev_cardapio"
            )
            refeicoes_previstas = st.slider(
                "Refeições previstas", min_value=50, max_value=600, value=300, step=1,
                key="prev_qtd_slider",
            )
            solicitar = st.form_submit_button(
                "Solicitar previsão", type="primary", use_container_width=True
            )

    pacote, erro_modelo = carregar_modelo()
    if erro_modelo:
        st.error(
            "Não foi possível carregar o modelo (confira se a versão do scikit-learn "
            f"no requirements.txt é a mesma do notebook). Detalhe: {erro_modelo}"
        )

    if solicitar:
        dia_semana = DIAS_SEMANA[data_prevista.weekday()]
        entrada_log = {
            "data": data_prevista.isoformat(),
            "dia_semana": dia_semana,
            "cardapio": cardapio_previsto,
            "refeicoes_previstas": int(refeicoes_previstas),
        }

        if pacote is None:
            with st.container(border=True):
                st.markdown("### Modelo ainda não conectado")
                st.write(
                    f"Nenhum arquivo de modelo ({ARQUIVO_MODELO_JSON} ou {ARQUIVO_MODELO}) foi encontrado "
                    "na pasta do app. Enquanto isso, nenhuma previsão é feita."
                )
            with st.expander("Ver dados que serão enviados ao modelo"):
                st.json(entrada_log)
        elif not cardapio_previsto.strip():
            st.error("Preencha o cardápio planejado antes de solicitar a previsão.")
        else:
            # Média histórica: registros do próprio app; se não houver, a média do treino.
            medidos = pd.to_numeric(df["sobras_nao_servidas_kg"], errors="coerce").dropna()
            if len(medidos) > 0:
                media_historica, origem_media = float(medidos.mean()), f"{len(medidos)} registros do app"
            else:
                media_historica, origem_media = float(pacote["media_treino"]), "média dos dados de treino"

            entrada = pd.DataFrame([{
                "refeicoes_previstas": int(refeicoes_previstas),
                "media_historica_sobras_kg": media_historica,
                "dia_semana": dia_semana,
                "cardapio": cardapio_previsto.strip(),
            }])[pacote["colunas"]]

            previsao = prever_com_modelo(pacote, entrada)

            with st.container(border=True):
                st.metric("Sobras previstas (não servidas)", f"{previsao:.1f} kg")
                detalhe = f"Dia: {dia_semana}"
                if "media_historica_sobras_kg" in pacote["colunas"]:
                    detalhe += f" • Média histórica usada: {media_historica:.1f} kg ({origem_media})"
                st.caption(detalhe)
            st.warning(
                "Previsão experimental, feita com poucos registros. Use como apoio ao "
                "planejamento e compare sempre com o que foi de fato medido."
            )
            if data_prevista.weekday() >= 5:
                st.info("O modelo só viu dias de segunda a sexta; fins de semana não têm base de treino.")
            faixa = pacote.get("faixa_refeicoes")
            if faixa and not (faixa[0] <= int(refeicoes_previstas) <= faixa[1]):
                st.info(
                    f"O modelo foi treinado com refeições previstas entre {faixa[0]} e {faixa[1]}. "
                    "Fora dessa faixa a estimativa é menos confiável."
                )
            usadas = ", ".join(pacote["colunas"]).replace("_", " ")
            st.caption(f"Variáveis usadas no cálculo: {usadas}. Turno, tipo de refeição e cardápio não entram.")
            with st.expander("Ver dados enviados ao modelo"):
                st.json(entrada.iloc[0].to_dict())

# ------------------------------------------------- HISTÓRICO E INDICADORES
else:
    st.subheader("Histórico e indicadores")
    if df.empty:
        with st.container(border=True):
            st.markdown("### Nenhum registro ainda")
            st.write(
                "Assim que você registrar a primeira refeição, os indicadores e "
                "gráficos aparecem aqui. Use a página **Registrar refeição** no menu."
            )
    else:
        visual = df.copy()
        for col in ["sobras_nao_servidas_kg", "restos_pratos_kg", "perdas_preparo_kg"]:
            visual[col] = pd.to_numeric(visual[col], errors="coerce")

        m1, m2, m3 = st.columns(3)
        with m1:
            with st.container(border=True):
                st.metric("Sobras não servidas (kg)", formatar_kg(visual["sobras_nao_servidas_kg"]))
        with m2:
            with st.container(border=True):
                st.metric("Restos de pratos (kg)", formatar_kg(visual["restos_pratos_kg"]))
        with m3:
            with st.container(border=True):
                st.metric("Perdas no preparo (kg)", formatar_kg(visual["perdas_preparo_kg"]))

        st.caption(
            "As três categorias são exibidas separadamente e não devem ser somadas "
            "como se fossem o mesmo tipo de sobra."
        )

        # Gráficos (somente com registros que têm peso de sobras medido)
        grafico = visual.dropna(subset=["sobras_nao_servidas_kg"]).copy()
        if not grafico.empty:
            grafico["data"] = pd.to_datetime(grafico["data"], errors="coerce")
            grafico = grafico.dropna(subset=["data"])
            g1, g2 = st.columns(2)
            with g1:
                with st.container(border=True):
                    st.markdown("#### Sobras não servidas ao longo do tempo")
                    por_dia = grafico.groupby("data")["sobras_nao_servidas_kg"].sum()
                    st.line_chart(por_dia, color="#2A8C41")
            with g2:
                with st.container(border=True):
                    st.markdown("#### Média de sobras por tipo de refeição")
                    por_tipo = (
                        grafico.groupby("tipo_refeicao")["sobras_nao_servidas_kg"]
                        .mean()
                        .rename(index=bonito)
                    )
                    st.bar_chart(por_tipo, color="#2A8C41")

        st.markdown("#### Todos os registros")
        st.dataframe(visual, use_container_width=True, hide_index=True)

        csv_bytes = visual.to_csv(index=False, sep=SEPARADOR).encode("utf-8-sig")
        st.download_button(
            "Baixar registros em CSV", data=csv_bytes,
            file_name="EcoPrato_Registro_Refeicoes.csv", mime="text/csv"
        )

st.sidebar.divider()
st.sidebar.caption("Projeto escolar • Protótipo inicial • Não contém previsão real até a integração com o modelo.")