# Referências internas nas fichas de classe

Piloto local de 2 de dezembro de 2026. Na ficha do Psiônico, a palavra “adaga” abre o equipamento em PT-BR. Ao trocar para EN, “dagger” abre a mesma ficha em inglês. O texto editorial continua sendo a fonte para a leitura e a impressão.

## Pesquisa e decisões

| Referência | Aplicação no D&D Tools |
| --- | --- |
| [Filtro de glossário do Moodle](https://docs.moodle.org/503/en/Glossary_auto-linking_filter) | Reconhecer nomes durante a apresentação e escolher em quais campos aplicar o filtro. O Moodle escolhe a primeira entrada homônima. No catálogo, duas versões plausíveis exigem identificação da fonte, por isso a ocorrência ambígua permanece como texto. |
| [Inventários de referências do Sphinx](https://www.sphinx-doc.org/en/master/usage/extensions/intersphinx.html) | Resolver um nome em um conjunto conhecido de destinos. Aqui o conjunto vem dos registros do catálogo, e cada objeto fornece sua própria URL no idioma ativo. |
| [Links internos do MediaWiki](https://www.mediawiki.org/wiki/Help:Links#Internal_links) | O texto visível pode ter grafia diferente do título de destino. Uma referência editorial explícita já existente tem prioridade sobre a automática. |
| [Foco visível do W3C](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html) | Mostrar contorno ao alcançar a palavra com Tab. O mouse revela o sublinhado. Em tela de toque, o link abre com um toque e tem a mesma aparência das palavras vizinhas. |

## Cobertura por template

Foram encontrados 29 templates sob `dndtools/templates/dnd` que usam `safe_catalog_html` ou `localized_html`. A contagem inclui páginas de início e ajuda, além de fichas. O sanitizador é uma fronteira compartilhada por conteúdos de propósitos diferentes.

| Área | Comportamento |
| --- | --- |
| Classes, versões desktop e móvel | As duas cópias de `character_class_variant_inner.html` chamam a mesma tag em `class_features_html`. O caminho público móvel legado redireciona para a página responsiva. |
| Perícias de classe e proficiência | O piloto reconhece a perícia acompanhada do atributo e o nome completo do equipamento na lista de proficiência, em parágrafos com cabeçalho reconhecido. Procura na publicação da variante e no Livro do Jogador 3.5. |
| Itens | A ficha tem um componente específico para pré-requisitos. Uma próxima ampliação deve manter seus destinos explícitos e a lógica de alternativas. |
| Magias e recursos suplementares, incluindo poderes | Têm campos próprios de descrição e mecânica. Uma futura ativação em texto livre exige exemplos de homônimos como “escudo”, que pode designar equipamento ou Magia. |
| Referências a capítulos | Existem índices de perícias por livro. Em produção, os índices do [Expanded Psionics Handbook](https://dndtools.quest/pt-br/skills/rulebook/expanded-psionics-handbook--65/) e do [Livro do Jogador](https://dndtools.quest/pt-br/skills/rulebook/players-handbook-v35--6/) responderam HTTP 200 e mostraram fichas. Para uma remissão futura, o rótulo pode dizer “Perícias deste livro”. Uma referência direta ao capítulo requer uma seção que realmente o reproduza. |

A tag busca os nomes em lote por tipo. Um nome em PT-BR precisa de tradução publicada e correspondente à versão atual da fonte. O vínculo exige nome completo e destino único. A primeira ocorrência elegível por parágrafo recebe o link e uma referência manual ao mesmo destino tem prioridade. Por exemplo, “adaga de veneno” continua sendo uma expressão inteira quando apenas “adaga” existe no índice.

## Validação local

- Os 153 testes Django passaram em banco de testes novo. A rodada inicial em banco reutilizado encontrou uma divergência de domínio no teste de sitemap.
- O teste de navegação em Chrome passou em 360, 390, 768 e 1440 px. A navegação real pela palavra na ficha do Psiônico chegou ao item correto nas duas línguas, tanto pela rota de classe quanto pela entrada móvel legada.
- Em cinco temas e dois idiomas, os pixels do parágrafo em repouso foram idênticos com e sem o link. A comparação incluiu tela e mídia de impressão emulada, totalizando 20 de 20 comparações iguais. Toque e impressão foram emulados no Chrome.
- Na ficha de teste do Psiônico, a geração dos links fez duas consultas em EN e quatro em PT-BR. Repetir o conteúdo dez vezes manteve essas contagens. São as consultas do recurso, e não o custo total da página.
- A integração verificou destino acessível, homônimos entre livros, tradução desatualizada e preservação do texto persistido. Os testes do fragmento incluem acentos, nomes compostos, links já existentes e preservação da formatação.

Para ampliar, recomenda-se escolher o próximo campo por família de ficha, levantar as expressões e os destinos nesse contexto e conferir exemplos reais nos dois idiomas. A descoberta por toque continua limitada pela aparência discreta solicitada. O comportamento foi exercitado localmente em Chrome. A implantação em produção é uma etapa posterior.
