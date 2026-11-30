# My D&D: coleções privadas — QA de 30/11/2026

## Escopo

- A área My D&D usa a conta já existente do phpBB. Coleções têm nome privado e guardam somente origem, tipo e ID das fichas. Nome e link da ficha vêm do endpoint individual do catálogo e entram em cache por cinco minutos; não há sincronização de contas nem importação para o HeroForge.
- Criar, renomear, excluir, salvar e remover são operações POST com token CSRF. Toda leitura e alteração de coleção exige o ID do dono. As páginas enviam `Cache-Control: private, no-store` e `X-Robots-Tag: noindex, nofollow`. Índices únicos impedem nome repetido na conta e referência repetida na coleção. A exclusão de conta apaga coleções e referências. Registros removidos do catálogo aparecem como indisponíveis e continuam removíveis.
- O menu do catálogo e as fichas apontam para o My D&D somente quando o fórum está habilitado. A UI do fórum oferece EN/PT-BR, estados vazio e de login, paginação de 20 referências e confirmação de exclusão da coleção. A política de privacidade passou a descrever esses dados.

## Validação local

- Antes de alterar o banco SQLite do laboratório, o volume `dndtools_forum_lab_data` foi arquivado em `%LOCALAPPDATA%\dndtools\forum-backups\20261130-before-my-dnd\forum_lab_data.tar.gz`; leitura do TAR passou e o SHA-256 é `B5377D2FF35EF875C5D2340273766FCDC40C89B8D30385DD4723F31A812DE4EE`.
- A migração `add_collections` foi aplicada no laboratório com a extensão previamente ativa, pelo script de ativação atualizado. As páginas anônimas `/forum/app.php/my-dnd` e `/forum/app.php/my-dnd/save/spell/1094` retornaram HTTP 200.
- `py -3 forum-lab/tests/smoke_my_dnd.py`: passou. Cobriu login com retorno à tela de salvar, POST anônimo e sem CSRF, isolamento entre duas contas, criação, nome inválido/repetido, salvamento e deduplicação, renomeação, remoção, exclusão, referência ausente, escape de HTML em nome de coleção, EN/PT-BR, largura mobile e limpeza de dados na exclusão da conta. As contas temporárias foram removidas.
- `py -3 forum-lab/tests/smoke_discussions.py`: passou para editor nativo, tópico ligado à ficha, idiomas, mobile e desktop.
- `docker compose run --rm --no-deps app python manage.py test dnd --noinput`: 133 testes passaram.
- `docker compose run --rm --no-deps app python manage.py makemigrations --check --dry-run`: nenhuma mudança de modelo Django.
- `docker compose run --rm --no-deps -e DND_DEBUG=0 ... app python manage.py check --deploy --fail-level WARNING`: nenhuma advertência com valores de configuração locais fictícios. A primeira execução sem essas variáveis falhou porque o modo de produção exige e-mail editorial, host, domínio e identidade configurados.
- `docker compose build app` e `docker compose -f compose.yaml -f compose.forum.local.yaml build forum_lab`: passaram; o build da aplicação recompilou o catálogo de mensagens PT-BR.
- `php -l` nos três novos arquivos PHP e no script de ativação: sem erros de sintaxe.

## Publicação e reversão

- O deploy normal verifica backup do fórum antes da atualização. O script de ativação desabilita e habilita novamente `dndtools/discussions` apenas quando a migração nova ainda está pendente; desabilitar não apaga tabelas. Não usar **purge** para reverter: o purge da extensão reverte o esquema e apaga também os dados de discussões.
- Para reverter somente o código, implantar o commit anterior mantendo as tabelas. Se houver falha de dados, interromper alterações na área e restaurar o backup do fórum conforme o procedimento do deploy, conferindo as coleções criadas depois do backup antes de decidir a recuperação.

## Limites e pendências

- O teste real foi no laboratório SQLite; a migração de produção MySQL será verificada no workflow e na leitura pública após o deploy.
- A política descreve o comportamento implementado, mas a identificação jurídica do controlador e a retenção exata dos backups e da Cloudflare ainda precisam da revisão do responsável registrada em `docs/identity-privacy-qa-2026-11-15.md`.
