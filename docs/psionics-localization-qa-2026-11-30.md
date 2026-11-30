# Localização do catálogo psiônico — QA de 30/11/2026

## Mudança

- Os rótulos de famílias e disciplinas são traduzidos na apresentação. Os valores em inglês armazenados no banco e usados nos filtros permanecem estáveis.
- A listagem e a ficha mostram nomes de classes com tradução aprovada; a busca em PT-BR encontra nomes traduzidos apenas quando o digest da tradução ainda corresponde à fonte.
- O teste editorial cobre troca EN/PT-BR, filtros, busca, ficha e fallback de tradução obsoleta.

## Validação local

- `docker compose build app`: passou.
- `py -3 scripts\prepare_test_db.py`: banco de testes preparado.
- `docker compose run --rm --no-deps app python manage.py test dnd --noinput`: 133 testes, OK.
- `docker compose run --rm --no-deps app python manage.py makemigrations --check --dry-run`: nenhuma mudança detectada.
- `docker compose run --rm --no-deps` com as variáveis de CI e `python manage.py check --deploy --fail-level WARNING`: nenhum problema.
- `py -3 scripts\browser_smoke.py`: passou em 360, 390, 768 e 1440 px; incluiu a listagem psiônica em 360 e 1440 px, com HTTP 200 e sem transbordamento horizontal.
- `git diff --check`: passou.

A primeira execução com `--keepdb` falhou somente no teste de sitemap porque o banco de testes reutilizado continha o domínio `example.com`. A repetição com banco novo passou integralmente. Essa falha não foi atribuída à alteração psiônica.

## Limites

- O smoke não confirmou a tradução psiônica com dados reais nem a troca de idioma nessa listagem. Essas verificações ainda exigem QA após implantação.
- Nenhuma importação de conteúdo ou implantação em produção foi feita nesta validação.
