# VagaCerta

Busca pequena e sob demanda para vagas de tecnologia. O usuário escolhe de uma a quatro
tecnologias, informa o país e clica em buscar. O aplicativo consulta fontes públicas em paralelo,
mantém os resultados apenas durante a requisição e retorna no máximo 20 vagas que mencionem
**todas** as tecnologias selecionadas.

## Arquitetura

- `apps/web`: Next.js App Router e TypeScript. Exibe a busca e filtra o modelo de trabalho no
  navegador depois que as vagas chegam.
- `apps/api`: FastAPI e HTTPX. Consulta Gupy, Greenhouse e Lever com limite global de 20 segundos.
- SQLite `:memory:`: criado para cada busca, usado apenas para deduplicar e ordenar vagas e fechado
  antes da resposta terminar. Nenhum histórico é persistido.
- `compose.yaml`: executa web e API; não há serviço de banco de dados.

## Executar com Docker

```bash
cp .env.example .env
docker compose up --build
```

Abra [http://localhost:3000](http://localhost:3000). A documentação interativa da API fica em
[http://localhost:8000/docs](http://localhost:8000/docs).

## Desenvolvimento local

API:

```bash
cd apps/api
python -m venv .venv
.venv/Scripts/activate
python -m pip install -e ".[dev]"
uvicorn job_finder_api.main:app --reload
```

Web:

```bash
cd apps/web
pnpm install
pnpm run dev
```

## Verificação

```bash
cd apps/api
python -m pytest
python -m ruff check src tests
python -m mypy

cd ../web
pnpm run lint
pnpm run build
```

## Fontes

- **Gupy:** usa a busca pública do portal. O endpoint do portal pode mudar sem aviso; falhas são
  mostradas como busca parcial.
- **Greenhouse:** usa a API pública de Job Boards. Configure identificadores de empresas em
  `GREENHOUSE_BOARDS`.
- **Lever:** usa a Postings API pública. Configure identificadores de empresas em `LEVER_SITES`.

O projeto não consulta LinkedIn nem Indeed. Greenhouse e Lever não oferecem busca global entre
empresas, portanto a cobertura depende dos quadros configurados. Uma fonte que falhar ou ultrapassar
20 segundos não impede que as demais retornem resultados.

## Contrato da busca

`POST /api/v1/jobs/search` aceita:

```json
{
  "technologies": ["node-js", "next-js"],
  "country": "Brasil"
}
```

A lista válida vem de `GET /api/v1/metadata/technologies`. Entradas livres para tecnologia não são
aceitas, tecnologias duplicadas são rejeitadas e o limite é quatro.
