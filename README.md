# Radar Hunter Community Edition

> Plataforma de código aberto para monitorar ofertas, registrar históricos de preços e comparar oportunidades com dados rastreáveis.

Radar Hunter is an early-stage, self-hosted project for collecting price observations from authorized RSS/Atom feeds, preserving their provenance and tracking changes over time.

**Status:** early development (0.1.1). This is not a production price comparison engine. No verified checkout prices, no automatic purchases and no claim of continuous monitoring.

## Português

O Radar Hunter ajuda a organizar ofertas publicadas em fontes autorizadas, com histórico local e distinção entre preço observado e preço confirmado na loja.

### O que funciona nesta versão

- Cadastro e sincronização manual de RSS/Atom com domínios explicitamente autorizados.
- Extração conservadora de valores em reais (BRL).
- Banco SQLite, identificação por fonte e item, deduplicação e histórico de alterações.
- API FastAPI, painel local de fontes, busca de ofertas e consulta ao histórico.
- Token de acesso opcional para uso local e obrigatório para conexões não locais.
- Testes automatizados no GitHub Actions para Python 3.11 e 3.12.

A interface original v0.3 está preservada em `frontend/v0.3-demo.html` como demonstração separada. Ela pode exibir exemplos fictícios e não usa automaticamente o novo backend.

### Instalação local / Local setup

Requer Python 3.11+.

```bash
git clone https://github.com/caldasdev2/radar-hunter.git
cd radar-hunter/backend
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cp .env.example .env
# Windows: Copy-Item .env.example .env
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --env-file .env
```

Abra http://127.0.0.1:8000 para o painel e http://127.0.0.1:8000/docs para a API.

Configure um token forte em `RADAR_API_TOKEN` no arquivo .env se necessário. Não compartilhe o token. Cadastre apenas feeds oficiais aos quais você tem acesso autorizado, usando o endereço completo obtido da fonte. Os hosts permitidos são definidos em `ALLOWED_FEED_HOSTS`. Não adicione domínios não confiáveis. Se o provedor exigir identificadores particulares, mantenha-os somente na configuração local, nunca no GitHub.

Após cadastrar uma fonte, clique em Sincronizar. A coleta é manual nesta versão, com intervalo mínimo de cinco minutos entre sincronizações bem-sucedidas no mesmo processo. Sem fontes cadastradas, o painel estará vazio.

Os registros são salvos em `backend/data/radar-hunter.sqlite3` por padrão. A base e o arquivo .env não devem ser versionados.

### Testes

```bash
cd backend
python -m unittest discover -s tests -v
```

O comando supõe que você está na raiz do repositório e já instalou as dependências. Os testes usam dados sintéticos e banco temporário, sem consultar lojas.

## English

Radar Hunter records explicitly stated BRL prices from authorized RSS/Atom feeds, stores price changes in SQLite and exposes them through a local FastAPI dashboard. Follow the local setup above, add an authorized RSS feed and manually synchronize it. The original v0.3 frontend remains a separate demo. Data from feeds is not a verified current retailer or checkout price.

## Architecture

```text
backend/app/
  main.py            FastAPI routes and local dashboard
  normalization.py   BRL parsing
  rss_feed.py        RSS/Atom parser
  store.py           SQLite and price history
  dashboard.html     Local interface
backend/tests/       Offline automated tests
frontend/            Preserved legacy demo
docs/                Roadmap and research references
```

## Roadmap and limitations

See [roadmap](docs/MODULES_ROADMAP.md), [research references](docs/REFERENCE_PROJECTS.md) and [security policy](SECURITY.md). Additional retailer APIs, price validation, matching across stores, automatic alerts and scheduled collection are future work. No production service or adoption metrics are claimed.

This version is a local, single-user application. Do not expose it to the public internet without additional security and deployment review.

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md). The project's own code is licensed under [MIT](LICENSE). Third-party dependencies retain their own licenses. Provider terms and permissions apply to feed access and data use.
