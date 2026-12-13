"""Viralizou: a amiga das novidades das redes (Streamlit + Groq)."""

from __future__ import annotations

import os
import random
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from groq import APIConnectionError, APIStatusError, Groq, RateLimitError

load_dotenv()

MODELO = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
# Na Groq o limite vale por modelo: se o principal estourar, o reserva continua atendendo.
MODELO_RESERVA = os.getenv("GROQ_MODEL_RESERVA", "openai/gpt-oss-20b").strip()
PROMPT_PATH = Path(__file__).with_name("prompt.md")
MAX_MENSAGENS_NO_CONTEXTO = 10
MOSTRAR_ERRO = os.getenv("MOSTRAR_ERRO", "").strip() == "1"

st.set_page_config(
    page_title="Viralizou! 🌸",
    page_icon="🌸",
    layout="centered",
    initial_sidebar_state="auto",
)

# ---------------------------------------------------------------------------
# Visual
# ---------------------------------------------------------------------------

ESTILOS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Bagel+Fat+One&family=Nunito:wght@500;700;800;900&display=swap');

  :root {
    --rosa: #D1006B;
    --rosa-vivo: #FF2E93;
    --rosa-claro: #FFC2DF;
    --amarelo: #FFD23F;
    --amarelo-claro: #FFF0B3;
    --ameixa: #3A0A2B;
  }




  
  /* Títulos das respostas do agente */
  .stApp :is(h1, h2, h3, h4, h5, h6),
  .stApp :is(h1, h2, h3, h4, h5, h6) span {
    color: #A8005B !important;
    -webkit-text-fill-color: #A8005B;
  }
  /* Base: letra grande e contraste alto, pensado para quem enxerga pouco */
  html { font-size: 19px; }

  .stApp {
    background: linear-gradient(180deg, #FFE3F0 0%, #FFF0F7 42%, #FFFFFF 100%);
    color: var(--ameixa);
    font-family: 'Nunito', sans-serif;
  }
  button, input, textarea, [data-testid="stMarkdownContainer"] { font-family: inherit; }

  [data-testid="stAppViewContainer"],
  [data-testid="stMain"],
  [data-testid="stHeader"],
  [data-testid="stBottom"],
  [data-testid="stBottom"] > div {
    background: transparent;
  }

    


  #MainMenu, footer { visibility: hidden; }

  .block-container {
    position: relative;
    z-index: 1;
    max-width: 860px;
    padding-top: 2rem;
  }

  /* ---------- Flores flutuando ---------- */
  [data-testid="stElementContainer"]:has(.flores) { height: 0; margin: 0; }

  .flores {
    position: fixed;
    inset: 0;
    overflow: hidden;
    pointer-events: none;
    z-index: 0;
  }

  .flor {
    position: absolute;
    bottom: -70px;
    left: var(--x);
    font-size: var(--s);
    opacity: 0;
    animation: flutuar var(--d) linear var(--a) infinite;
    will-change: transform, opacity;
  }

  @keyframes flutuar {
    0%   { transform: translate3d(0, 0, 0) rotate(0deg); opacity: 0; }
    8%   { opacity: var(--op); }
    50%  { transform: translate3d(var(--dx), -60vh, 0) rotate(160deg); }
    92%  { opacity: var(--op); }
    100% { transform: translate3d(calc(var(--dx) * -1), -125vh, 0) rotate(340deg); opacity: 0; }
  }

  @media (prefers-reduced-motion: reduce) {
    .flores { display: none; }
  }

  /* ---------- Capa de revista ---------- */
  .capa {
    position: relative;
    background:
      radial-gradient(circle at 1px 1px, rgba(255,255,255,.22) 2px, transparent 2.6px) 0 0 / 22px 22px,
      linear-gradient(135deg, #FF2E93 0%, #D1006B 58%, #8E0A5C 100%);
    border: 4px solid var(--ameixa);
    border-radius: 28px;
    padding: 1.7rem 1.8rem 1.5rem;
    margin-bottom: 1.4rem;
    box-shadow: 8px 8px 0 var(--amarelo);
  }

  .capa .marca {
    font-family: 'Bagel Fat One', 'Nunito', sans-serif;
    font-size: 4.4rem;
    line-height: 1;
    color: #FFFFFF;
    text-shadow: 4px 4px 0 var(--ameixa);
    transform: rotate(-1.5deg);
    transform-origin: left center;
    margin: 0 0 .7rem;
  }

  .capa .slogan {
    font-size: 1.3rem;
    font-weight: 800;
    line-height: 1.4;
    color: #FFFFFF;
    margin: 0 0 1rem;
    max-width: 30ch;
  }

  .capa .faixa {
    display: inline-block;
    background: var(--amarelo);
    color: var(--ameixa);
    font-weight: 900;
    font-size: 1.02rem;
    padding: .45rem 1rem;
    border: 3px solid var(--ameixa);
    border-radius: 999px;
    transform: rotate(-1deg);
  }

  .capa .selo {
    position: absolute;
    top: -22px;
    right: -14px;
    width: 104px;
    height: 104px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--amarelo);
    color: var(--ameixa);
    font-family: 'Bagel Fat One', 'Nunito', sans-serif;
    font-size: 1.55rem;
    text-align: center;
    line-height: 1;
    border: 4px solid var(--ameixa);
    border-radius: 50%;
    transform: rotate(12deg);
  }

  @media (max-width: 640px) {
    .capa { padding: 1.4rem 1.2rem 1.2rem; }
    .capa .marca { font-size: 3rem; }
    .capa .slogan { font-size: 1.12rem; }
    .capa .selo { width: 78px; height: 78px; font-size: 1.15rem; top: -18px; right: -6px; }
  }

  .chamada {
    font-family: 'Bagel Fat One', 'Nunito', sans-serif;
    font-size: 1.6rem;
    color: var(--rosa);
    margin: 1.2rem 0 .6rem;
  }

  /* ---------- Conversa ---------- */
  div[data-testid="stChatMessage"] {
    background: #FFFFFF;
    border: 3px solid var(--rosa-vivo);
    border-radius: 24px 24px 24px 6px;
    padding: 1rem 1.2rem;
    margin-bottom: .9rem;
    box-shadow: 5px 5px 0 var(--rosa-claro);
  }

  div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: var(--amarelo-claro);
    border-color: var(--amarelo);
    border-radius: 24px 24px 6px 24px;
    box-shadow: 5px 5px 0 #FFE58A;
  }

  div[data-testid="stChatMessage"] p,
  div[data-testid="stChatMessage"] li {
    font-size: 1.1rem;
    line-height: 1.65;
    color: var(--ameixa);
  }

  div[data-testid="stChatInput"] {
    background: #FFFFFF;
    border: 3px solid var(--rosa);
    border-radius: 22px;
  }

  div[data-testid="stChatInput"] textarea {
    font-size: 1.15rem;
    color: var(--ameixa);
    color: #FFFFFF !important; 
  }

  /* ---------- Botões grandes ---------- */
  .stButton > button {
    background: #FFFFFF;
    color: var(--ameixa);
    border: 3px solid var(--rosa);
    border-radius: 18px;
    min-height: 4rem;
    padding: .6rem 1rem;
    font-weight: 800;
    white-space: normal;
    box-shadow: 4px 4px 0 var(--rosa-claro);
    transition: background .15s ease, color .15s ease;
  }

  .stButton > button p { font-size: 1.08rem; font-weight: 800; }

  .stButton > button:hover {
    background: var(--rosa);
    border-color: var(--rosa);
    color: #FFFFFF;
  }

  .stButton > button:hover p { color: #FFFFFF; }

  .stButton > button:focus-visible {
    outline: 4px solid var(--ameixa);
    outline-offset: 3px;
  }

  /* ---------- Barra lateral ---------- */
  section[data-testid="stSidebar"] {
    background: var(--amarelo-claro);
    border-right: 4px solid var(--amarelo);
  }

  section[data-testid="stSidebar"] label p {
    font-weight: 800;
    font-size: 1.02rem;
    color: var(--ameixa);
  }

  .cartao-titulo {
    font-family: 'Bagel Fat One', 'Nunito', sans-serif;
    font-size: 1.8rem;
    line-height: 1.1;
    color: var(--rosa);
    margin: 0 0 .4rem;
  }

  .cartao-texto {
    font-size: .98rem;
    color: #7A0C46 !important; 
    line-height: 1.5;
    margin: 0 0 1rem;
  }

  .aviso {
    font-size: .9rem;
    line-height: 1.5;
    margin-top: 1rem;
     color: #7A0C46 !important; 
  }

    .stApp :is(table, th, td),
  .stApp :is(th, td) * {
    color: #7A0C46 !important;
    -webkit-text-fill-color: #7A0C46;
</style>
"""

FLORES_EMOJIS = ["🌸", "🌺", "🌼", "🌷", "🌹", "🌻", "💐", "🌸", "🌺", "🌼"]


def aplicar_estilos() -> None:
    st.markdown(ESTILOS, unsafe_allow_html=True)


def desenhar_flores(quantidade: int = 16) -> None:
    """Flores subindo devagar pelo fundo. Sem linhas em branco: o Markdown quebraria o HTML."""
    sorteio = random.Random(11)
    flores = []
    for i in range(quantidade):
        x = (i + sorteio.uniform(0.1, 0.9)) * (100 / quantidade)
        flores.append(
            '<span class="flor" style="'
            f"--x:{x:.1f}%;"
            f"--s:{sorteio.randint(26, 54)}px;"
            f"--d:{sorteio.randint(18, 32)}s;"
            f"--a:-{sorteio.randint(0, 30)}s;"
            f"--dx:{sorteio.randint(20, 70)}px;"
            f"--op:{sorteio.uniform(0.45, 0.8):.2f}"
            f'">{FLORES_EMOJIS[i % len(FLORES_EMOJIS)]}</span>'
        )
    st.markdown(
        f'<div class="flores" aria-hidden="true">{"".join(flores)}</div>',
        unsafe_allow_html=True,
    )


def desenhar_capa() -> None:
    st.markdown(
        '<div class="capa">'
        '<div class="selo" aria-hidden="true">Extra!</div>'
        '<div class="marca" role="heading" aria-level="1">Viralizou!</div>'
        '<p class="slogan">Tudo o que bomba nas redes, explicado com carinho.</p>'
        '<span class="faixa">Sua amiga das novidades 💛 sem pressa e sem “internetês”</span>'
        "</div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Perfil da pessoa
# ---------------------------------------------------------------------------

TRATAMENTOS = ["Dona", "Seu", "Só o nome"]


def como_chamar() -> str:
    nome = st.session_state.get("nome", "").strip()
    tratamento = st.session_state.get("tratamento", "Dona")
    if not nome:
        return ""
    return nome if tratamento == "Só o nome" else f"{tratamento} {nome}"


def artista_favorito() -> str:
    return st.session_state.get("artista", "").strip()


def montar_perfil() -> str:
    chamada = como_chamar()
    artista = artista_favorito()
    linhas = []
    if chamada:
        linhas.append(f"- A pessoa quer ser chamada de: {chamada}.")
    else:
        linhas.append("- Ainda não sei o nome da pessoa. Pergunte com carinho, sem insistir.")
    if artista:
        linhas.append(f"- Artista favorito: {artista}.")
    return "\n".join(linhas)


def saudacao() -> str:
    chamada = como_chamar()
    artista = artista_favorito()
    abertura = f"Oi, oi, {chamada}! 🌸" if chamada else "Oi, oi, oi! 🌸"
    apresentacao = (
        f"{abertura} Que alegria ter você aqui!\n\n"
        "Eu sou a **Viralizou**, sua amiga das novidades das redes. Eu conto o que está "
        "bombando no Instagram, no X e no TikTok com calma, com carinho e sem “internetês” "
        "(aquele jeito de falar cheio de palavra difícil)."
    )
    if not chamada:
        pergunta = "Pra gente começar com o pé direito: **como posso te chamar?** 💛"
    elif not artista:
        pergunta = (
            "Me conta uma coisa: **qual cantora ou cantor você mais gosta de ouvir?** 🎤 "
            "Assim eu fico de olho nas novidades por você!"
        )
    else:
        pergunta = (
            f"Vi aqui que você gosta de **{artista}**, que bom gosto! 🎶 "
            "Quer que eu veja se tem novidade, ou prefere saber o que está bombando hoje?"
        )
    return f"{apresentacao}\n\n{pergunta}"


def barra_lateral() -> None:
    with st.sidebar:
        st.markdown(
            '<div class="cartao-titulo">Cartãozinho da amiga 💌</div>'
            '<p class="cartao-texto">Conta um pouquinho de você pra Viralizou. '
            "É tudo opcional, e eu também posso perguntar na conversa!</p>",
            unsafe_allow_html=True,
        )
        st.text_input("Como posso te chamar?", key="nome", placeholder="Ex.: Maria")
        st.selectbox("Como devo te tratar?", TRATAMENTOS, key="tratamento")
        st.text_input(
            "Quem você mais gosta de ouvir?",
            key="artista",
            placeholder="Cantora, cantor ou dupla",
        )
        st.button("🌷 Começar conversa nova", on_click=reiniciar, use_container_width=True)
        st.markdown(
            '<p class="aviso">Eu pesquiso na internet, mas posso errar. '
            "Na dúvida, confira em portais como G1 ou UOL. 💛</p>",
            unsafe_allow_html=True,
        )


def reiniciar() -> None:
    st.session_state.mensagens = [{"role": "assistant", "content": ""}]
    st.session_state.pop("pendente", None)


# ---------------------------------------------------------------------------
# Conversa com a Groq
# ---------------------------------------------------------------------------

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
MESES = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]
CITACAO = re.compile(r"【[^】]*】")


def agora_brasil() -> datetime:
    try:
        from zoneinfo import ZoneInfo

        return datetime.now(ZoneInfo("America/Sao_Paulo"))
    except Exception:
        return datetime.now(timezone(timedelta(hours=-3)))


def data_por_extenso() -> str:
    hoje = agora_brasil()
    return f"{DIAS[hoje.weekday()]}, {hoje.day} de {MESES[hoje.month - 1]} de {hoje.year}"


def montar_system_prompt() -> str:
    base = PROMPT_PATH.read_text(encoding="utf-8")
    return (
        f"{base}\n\n"
        f"# HOJE\nA data de hoje é {data_por_extenso()}.\n\n"
        f"# QUEM ESTÁ CONVERSANDO COM VOCÊ\n{montar_perfil()}\n"
    )


def obter_chave() -> str:
    chave = os.getenv("GROQ_API_KEY", "").strip()
    if not chave:
        try:
            chave = str(st.secrets.get("GROQ_API_KEY", "")).strip()
        except Exception:
            chave = ""
    return "" if chave == "cole_sua_chave_aqui" else chave


@st.cache_resource(show_spinner=False)
def obter_cliente(chave: str) -> Groq:
    return Groq(api_key=chave)


def limpar_resposta(texto: str) -> str:
    return CITACAO.sub("", texto or "").strip()


def pedir_resposta(cliente: Groq, historico: list[dict]) -> str:
    mensagens = [{"role": "system", "content": montar_system_prompt()}]
    for m in historico[-MAX_MENSAGENS_NO_CONTEXTO:]:
        if m["content"]:
            mensagens.append({"role": m["role"], "content": m["content"]})

    def chamar(modelo: str):
        return cliente.chat.completions.create(
            model=modelo,
            messages=mensagens,
            tools=[{"type": "browser_search"}],
            tool_choice="auto",
            temperature=0.6,
            max_completion_tokens=2048,
            reasoning_effort="low",
        )

    modelos = [MODELO] + ([MODELO_RESERVA] if MODELO_RESERVA and MODELO_RESERVA != MODELO else [])

    def tentar_todos():
        ultimo_erro = None
        for modelo in modelos:
            try:
                return chamar(modelo)
            except RateLimitError as erro:  # limite estourado: tenta o próximo modelo
                ultimo_erro = erro
        raise ultimo_erro

    try:
        resposta = tentar_todos()
    except RateLimitError as erro:
        # Todos no limite: espera o tempo que a Groq pedir e tenta mais uma vez.
        espera = 8.0
        try:
            espera = min(float(erro.response.headers.get("retry-after", espera)), 25.0)
        except Exception:
            pass
        time.sleep(espera + 1)
        resposta = tentar_todos()
    texto = limpar_resposta(resposta.choices[0].message.content)
    return texto or "Ai, me enrolei aqui! 🙈 Pode me perguntar de novo, por favorzinho?"


def mensagem_de_erro(erro: Exception) -> str:
    if isinstance(erro, RateLimitError):
        return (
            "Opa, muita gente conversando comigo ao mesmo tempo! 🌸 "
            "Espera um minutinho e me pergunta de novo, tá?"
        )
    if isinstance(erro, APIConnectionError):
        return (
            "Ai, parece que a internet deu uma escorregada por aqui. 📶 "
            "Tenta de novo daqui a pouquinho?"
        )
    if isinstance(erro, APIStatusError):
        return (
            "Tive um probleminha técnico do meu lado, mas não foi culpa sua! 💛 "
            "Tenta de novo em instantes."
        )
    return "Me atrapalhei com uma coisa aqui, mas não foi culpa sua! 💛 Tenta de novo?"


# ---------------------------------------------------------------------------
# Tela
# ---------------------------------------------------------------------------

AVATARES = {"assistant": "🌸", "user": "💛"}


def sugestoes() -> list[tuple[str, str]]:
    artista = artista_favorito()
    if artista:
        novidades = (
            f"🎤 Novidades de {artista}",
            f"Viralizou, o que há de novo com {artista}?",
        )
    else:
        novidades = (
            "🎤 Novidades da minha cantora favorita",
            "Quero saber novidades de uma cantora que eu gosto, mas antes me pergunte de quem eu gosto.",
        )
    return [
        ("🔥 O que está bombando hoje?", "Viralizou, o que está rolando de mais comentado nas redes hoje?"),
        (
            "📖 Me explica as palavras da internet",
            "Me explica o que quer dizer “trend”, “FYP” e “viralizar”, por favor.",
        ),
        novidades,
        (
            "💌 Só quero bater um papo",
            "Oi, Viralizou! Hoje eu quero só bater um papo. Me faz umas perguntas pra gente se conhecer?",
        ),
    ]


def main() -> None:
    aplicar_estilos()
    desenhar_flores()
    barra_lateral()
    desenhar_capa()

    chave = obter_chave()
    if not chave:
        st.error(
            "A chave da Groq (GROQ_API_KEY) ainda não foi configurada. "
            "Coloque ela no arquivo .env ou nas variáveis do Render e abra o app de novo."
        )
        st.stop()
    cliente = obter_cliente(chave)

    if "mensagens" not in st.session_state:
        reiniciar()
    mensagens = st.session_state.mensagens

    # A saudação muda conforme o cartãozinho da barra lateral.
    if len(mensagens) == 1:
        mensagens[0]["content"] = saudacao()

    prompt = st.chat_input("Escreva aqui, com calma... 💬")
    if not prompt:
        prompt = st.session_state.pop("pendente", None)

    for m in mensagens:
        with st.chat_message(m["role"], avatar=AVATARES[m["role"]]):
            st.markdown(m["content"])

    if len(mensagens) == 1 and not prompt:
        st.markdown('<div class="chamada">Por onde a gente começa? 👇</div>', unsafe_allow_html=True)
        colunas = st.columns(2)
        for i, (rotulo, texto) in enumerate(sugestoes()):
            if colunas[i % 2].button(rotulo, key=f"sugestao_{i}", use_container_width=True):
                st.session_state.pendente = texto
                st.rerun()

    if prompt:
        mensagens.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar=AVATARES["user"]):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar=AVATARES["assistant"]):
            with st.spinner("Um instantinho, vou ver isso pra você... 🔎"):
                try:
                    resposta = pedir_resposta(cliente, mensagens)
                    erro_tecnico = ""
                except Exception as erro:  # noqa: BLE001
                    resposta = mensagem_de_erro(erro)
                    erro_tecnico = f"{type(erro).__name__}: {erro}"
            st.markdown(resposta)
            if erro_tecnico and MOSTRAR_ERRO:
                st.caption(f"Detalhe técnico: {erro_tecnico}")
        mensagens.append({"role": "assistant", "content": resposta})


main()
