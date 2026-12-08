# Manto Guardião — validação local de 02/12/2026

## Correção

O cabeçalho de Damp Power, Complete Psionic, p. 82, inclui acesso pelo manto Guardian. A lista de escolhas do modelo não incluía esse manto, e o importador recusava um registro válido.

- Incluído `Guardian` nas escolhas existentes de `PsionicMantleLevel` e `Guardião` no catálogo PT-BR.
- A inspeção da ficha local revelou também `Telepath` sem tradução na especialidade. Incluído `Telepata` no catálogo PT-BR, preservando `Telepath` como valor canônico.
- Migração 0013 mantém o estado do Django consistente. `sqlmigrate dnd 0013` confirmou operação sem SQL (`no-op`); não há transformação de dados existentes.
- O teste cobre prévia sem gravação, publicação, conservação de classe/manto/nível/custo e alternância EN → PT-BR → EN sem mudar o valor canônico armazenado.

## Verificações executadas

- Antes da correção, o novo teste reproduziu a rejeição `Choose a known mantle and leave its specialty blank`.
- `python manage.py test dnd.test_psionic_accesses --noinput`: 6 testes aprovados em MySQL local descartável.
- `python manage.py compilemessages --locale pt_BR`: concluído.
- `git diff --check`: aprovado.
- O validador do importador aceitou 37 originais e 37 traduções de um pacote privado em transação MySQL explicitamente somente leitura. Nenhuma gravação nessa conferência.
- A execução conjunta dos seis testes de acesso psiônico e da regressão de rótulo de preço equivalente aprovou os sete casos. `makemigrations --check --dry-run` não encontrou mudanças de modelo sem migração.

## Limites

Não houve deploy desta correção nem publicação do pacote em produção nesta etapa. Os arquivos editoriais, fontes e resultados detalhados ficam fora do Git. Alterações locais anteriores em outros arquivos foram preservadas.
