# Viralizou 🌸

A Viralizou é uma amiga virtual que explica trends, fofocas e palavras da internet (Instagram, X e TikTok) para idosos, pais, mães e quem não fica o dia todo nas redes. Ela trata a pessoa por "Dona ___" ou "Seu ___", conversa com carinho, faz perguntas para conhecer a pessoa (cantora favorita e outras) e pesquisa na web antes de contar o que está acontecendo agora.

O app usa Streamlit e a API da Groq.

## Arquivos

- `app.py`: telas, visual (capa de revista, flores flutuando) e conversa com a Groq.
- `prompt.md`: personalidade e regras da Viralizou. Para mudar o jeito dela falar, edite aqui.
- `.streamlit/config.toml`: tema claro com as cores do app.

## Rodar no computador

1. Instale Python 3.12 ou mais novo.
2. Na pasta do projeto:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

3. Abra o `.env` e coloque sua chave da Groq no lugar de `cole_sua_chave_aqui`. A chave fica em [console.groq.com/keys](https://console.groq.com/keys).
4. Suba o app:

```bash
streamlit run app.py
```

## GitHub

A chave não entra no repositório. O arquivo `.gitignore` deixa o `.env` de fora.

```bash
git init
git add .
git commit -m "Viralizou: amiga das novidades das redes"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/viralizou.git
git push -u origin main
```

## Render

1. No [Render](https://dashboard.render.com), escolha **New +** e **Blueprint**.
2. Conecte o repositório do GitHub. O arquivo `render.yaml` já descreve o serviço.
3. Quando o Render pedir `GROQ_API_KEY`, cole a mesma chave do `.env`.
4. Espere o deploy. O endereço público aparece no painel do serviço.

Se preferir criar o serviço na mão: **New +** → **Web Service**, runtime Python, build `pip install -r requirements.txt`, start:

```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true
```

Variáveis: `GROQ_API_KEY` (secreta) e `PYTHON_VERSION=3.12.8`.
