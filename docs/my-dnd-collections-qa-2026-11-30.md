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
- O workflow exige avanço de SHA. Para reverter somente o código, criar no `master` novos commits que revertam primeiro o merge `83ccaee` e depois o merge `8842678` (com `git revert -m 1`), validar e implantar esse novo HEAD. Manter as tabelas do fórum: o código anterior as ignora e as coleções voltam a ficar disponíveis se a funcionalidade for reaplicada. Se houver falha de dados, interromper alterações na área e restaurar o backup do fórum conforme o procedimento do deploy, conferindo as coleções criadas depois do backup antes de decidir a recuperação.

## Produção verificada

- PRs [#22](https://github.com/lagame/dndtools-1/pull/22) e [#23](https://github.com/lagame/dndtools-1/pull/23) foram integradas. O CI do merge final [46454861270](https://github.com/lagame/dndtools-1/actions/runs/46454861270) passou. O deploy [46455547711](https://github.com/lagame/dndtools-1/actions/runs/46455547711) publicou `83ccaee30bf0af33176e09462bbd09ba9cd68e22`.
- O workflow verificou o backup do fórum em `/var/backups/dndtools/forum-20261130-155410` e o backup MySQL em `/srv/rvn-storage/backups/dndtools/dndtools-mysql-2026-11-30-125357.sql.gz`; a ativação da extensão foi registrada no log. A leitura direta do VPS confirmou o SHA, a árvore Git limpa, serviços ativos e as tabelas `phpbb_dnd_collections` e `phpbb_dnd_collection_items` criadas e vazias.
- As páginas públicas PT-BR e EN, a tela de salvar, o link na ficha e o fórum retornaram HTTP 200. As páginas My D&D enviaram `no-store` e `noindex`; uma coleção requisitada sem login retornou HTTP 403. `www.dndtools.quest` redirecionou para o domínio principal. Os containers vizinhos HeroForge e Cursai permaneceram ativos.

## Limites e pendências

- O teste autenticado de ponta a ponta foi feito no laboratório SQLite. O fórum de produção também usa SQLite; o esquema e as páginas públicas foram conferidos após o deploy, mas não foi criada uma conta temporária em produção para testar operações autenticadas.
- A política descreve o comportamento implementado, mas a identificação jurídica do controlador e a retenção exata dos backups e da Cloudflare ainda precisam da revisão do responsável registrada em `docs/identity-privacy-qa-2026-11-15.md`.
