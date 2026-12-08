# -*- coding: utf-8 -*-
"""Build traducao-pt.json + amostra-revisao.md for Races of Destiny (local review only)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

ILLUMIAN_TRAITS = r"""* Signos Luminosos (Sob): Os signos que orbitam a cabeça de um illumiano brilham suavemente, fornecendo iluminação igual à de uma vela. Illumianos podem fazer seus signos desaparecerem concentrando-se por um momento (uma ação padrão), mas não recebem os benefícios dos signos e não podem usar quaisquer habilidades especiais concedidas por palavras illumianas (veja abaixo) enquanto estiverem apagados. Restaurar a visibilidade dos signos é uma ação livre. Signos luminosos (incluindo signos de poder; veja abaixo) são insubstanciais e desaparecem em qualquer matéria que toquem. Os signos de um illumiano permanecem presentes e em efeito mesmo quando o illumiano assume outra forma, a menos que ela perca suas habilidades sobrenaturais como resultado da mudança de forma. Um mago illumiano que lance uma magia polimorfia em si mesmo retém seus signos, mas um illumiano que se torne zumbi os perde.

* Ressonância Glífica (Ext): Illumianos são a incorporação física de uma linguagem mágica, por isso interagem de modo estranho com magias baseadas em símbolos. Esse grupo inclui todas as magias cujos nomes contêm a palavra glifo, runa, signo ou símbolo (tais magias no Livro do Jogador incluem runas explosivas, glifo de proteção, glifo de proteção maior, signo da serpente sépia e as várias magias de símbolo). Quando um illumiano encontra tal magia, uma de duas coisas acontece: ou a ressonância do illumiano sobrepuja a magia, ou a magia estrangeira corrompe a linguagem mística que define o illumiano. Illumianos têm penalidade racial de −4 em testes de resistência contra esses efeitos se seu nível for menor que o nível de conjurador da magia. Se o nível de um illumiano for igual ou superior ao nível de conjurador da magia, ela é imune ao efeito.

* Signos de Poder (Sob): Além da série de signos luminosos fracamente brilhantes que orbitam sua cabeça, um illumiano de 1º nível tem um único signo de poder brilhantemente luminoso que lhe concede certos bônus (veja abaixo). Um signo de poder pode ser distinguido dos outros signos que cercam um illumiano com um teste de Observar CD 10, e identificado com um teste de Conhecimento (arcano) CD 15. Ao atingir o 2º nível em qualquer classe, um illumiano ganha um segundo signo de poder diferente, e o bônus concedido por cada signo de poder aumenta para +2. Dependendo da combinação de signos de poder que escolher, um illumiano ganha uma ou mais habilidades especiais extras (veja Palavras Illumianas, abaixo). O benefício de cada signo de poder é dado abaixo, junto com a tradução em Comum do nome illumiano de cada signo.

_Aesh_ (“vigor”): bônus de +1 em testes de Força e testes de perícia baseados em Força.

_Hoon_ (“vida”): bônus de +1 em testes de Sabedoria, testes de Constituição e testes de perícia baseados em Sabedoria ou Constituição.

_Krau_ (“magia”): bônus de +1 no nível de conjurador para todas as magias e habilidades semelhantes a magia (até um valor máximo igual ao nível de personagem do illumiano).

_Naen_ (“mente”): bônus de +1 em testes de Inteligência e testes de perícia baseados em Inteligência.

_Uur_ (“graça”): bônus de +1 em testes de Destreza e testes de perícia baseados em Destreza.

_Vaul_ (“alma”): bônus de +1 em testes de Carisma e testes de perícia baseados em Carisma.

* Palavras Illumianas (Sob): Cada combinação dos nomes de dois signos de poder forma uma palavra illumiana de grande poder e, assim, concede habilidades extras a um personagem que possua esses dois signos de poder. O benefício de cada palavra de poder é descrito abaixo.

_Aeshkrau_: O illumiano pode usar sua pontuação de Força para determinar as magias bônus que ganha por uma pontuação de habilidade alta, em vez da pontuação de habilidade normalmente usada por sua classe para determinar esse recurso. Se tiver mais de uma classe de conjuração, ela pode usar sua pontuação de Força no lugar de qualquer ou todas as pontuações de habilidade usadas por essas classes para esse fim.

_Aeshoon_: Duas vezes por dia, o illumiano pode gastar uma tentativa de reprimir ou comandar mortos-vivos como ação rápida para ganhar um bônus em jogadas de dano de arma igual ao seu bônus de Sabedoria. Esse efeito dura até o início de seu próximo turno e se aplica apenas a armas com as quais ela selecionou o talento Foco em Arma.

_Aeshuur_: Quando o illumiano causa dano a um alvo com um ataque furtivo ou um acerto crítico, ela ganha bônus de esquiva de +2 na CA contra aquele alvo até o início de seu próximo turno.

_Hoonkrau_: O illumiano pode gastar uma tentativa de reprimir mortos-vivos como ação rápida para adicionar 1d8 pontos ao dano curado por qualquer magia de curar que lançar antes do fim de seu próximo turno, ou uma tentativa de comandar mortos-vivos como ação rápida para adicionar 1d8 pontos ao dano causado por qualquer magia de infligir que lançar antes do fim de seu próximo turno. O illumiano pode usar essa habilidade duas vezes por dia.

_Hoonvaul_: Duas vezes por dia, o illumiano pode gastar um espaço de magia (mas não um espaço contendo uma magia preparada) como ação rápida para ganhar um bônus igual ao nível da magia em testes de reprimir, jogadas de dano de reprimir, e em jogadas de ataque e dano ao fazer um ataque de expurgo. Esse efeito dura até o início do próximo turno do illumiano.

_Naenaesh_: Durante o período em que o illumiano prepara magias, ela pode escolher deixar até dois espaços de magia vazios para ganhar a capacidade de lançar qualquer outra magia preparada (ou magias) do mesmo nível como se tivesse sido preparada com o talento Magia Sem Gestos. Esse efeito dura até a próxima vez que o illumiano preparar magias. Ela não pode preencher o espaço de magia vago (ou espaços) até a próxima vez que preparar magias.

_Naenhoon_: Duas vezes por dia, o illumiano pode gastar uma ou mais tentativas de reprimir ou comandar mortos-vivos como ação rápida para adicionar um efeito de metamagia a uma magia que está lançando, sem efeito no tempo de lançamento ou no nível efetivo da magia. Ela deve ter o talento de metamagia cujo efeito deseja aplicar. O illumiano deve gastar um número de tentativas de reprimir ou comandar mortos-vivos igual ao ajuste de nível normal do talento de metamagia (por exemplo, custa duas tentativas de reprimir ou comandar para aplicar um efeito de Potencializar Magia). Se escolher aplicar o efeito de Elevar Magia, custa-lhe uma tentativa de reprimir por nível que elevar a magia, até um máximo de 9º nível.

_Naenkrau_: Durante o período em que o illumiano prepara magias, ela pode escolher deixar até dois espaços de magia vazios para adicionar +1 às CDs de teste de resistência de todas as suas outras magias daquele nível (incluindo magias de classes diferentes). Se deixar dois espaços de magia vazios, eles devem ser de níveis de magia diferentes. Esse efeito dura até a próxima vez que o illumiano preparar magias. Ela não pode preencher o espaço de magia vago (ou espaços) até a próxima vez que preparar magias.

_Uurhoon_: Duas vezes por dia, o illumiano pode gastar um espaço de magia (mas não um espaço contendo uma magia preparada) como ação rápida para ganhar um bônus de intuição igual ao seu bônus de Sabedoria em testes de resistência de Reflexos e ao seu bônus de Destreza em testes de nível de conjurador para superar resistência a magia. Esse efeito dura 1 minuto por nível do espaço de magia gasto.

_Uurkrau_: O illumiano pode usar sua pontuação de Destreza para determinar as magias bônus que ganha por uma pontuação de habilidade alta, em vez da pontuação de habilidade normalmente usada por sua classe para determinar esse recurso. Se tiver mais de uma classe de conjuração, ela pode usar sua pontuação de Destreza no lugar de qualquer ou todas as pontuações de habilidade usadas por suas classes para esse fim.

_Uurnaen_: Durante o período em que o illumiano prepara magias, ela pode escolher deixar um espaço de magia de 1º ou 2º nível vazio para adicionar um bônus de intuição igual ao nível do espaço de magia em jogadas de ataque ao fazer um golpe desarmado ou um ataque furtivo. Esse efeito dura até a próxima vez que o illumiano preparar magias. Ela não pode preencher o espaço de magia vago até a próxima vez que preparar magias.

_Vaulaesh_: Duas vezes por dia, o illumiano pode gastar um espaço de magia (mas não um espaço contendo uma magia preparada) como ação rápida para ganhar um bônus de intuição igual ao nível da magia na CA e em jogadas de dano de arma. Esse efeito dura até o início do próximo turno do illumiano, e o bônus de dano se aplica apenas a armas com as quais ela selecionou o talento Foco em Arma.

_Vaulkrau_: Duas vezes por dia, o illumiano pode gastar um espaço de magia (mas não um espaço contendo uma magia preparada) como ação imediata para ganhar um bônus de intuição igual ao nível da magia no próximo teste de resistência que fizer antes do início de seu próximo turno.

_Vaulnaen_: Duas vezes por dia, o illumiano pode usar um espaço de magia (mas não um espaço contendo uma magia preparada) para lançar espontaneamente qualquer de suas magias preparadas do mesmo nível de magia. Por exemplo, um bardo de 3º nível/mago de 1º nível que tenha preparado mãos flamejantes como magia de mago poderia usar um de seus espaços de magia de bardo de 1º nível para lançar mãos flamejantes. A magia é lançada usando o nível de conjurador no qual foi preparada (o bardo/mago no exemplo acima lançaria mãos flamejantes como conjurador de 1º nível).

_Vauluur_: O illumiano pode gastar um espaço de magia (mas não uma magia preparada) como ação rápida para adicionar 1d6 por nível de magia às suas jogadas de dano de golpe desarmado e às suas jogadas de dano de ataque furtivo. Esse efeito dura até o início de seu próximo turno, e ela pode usá-lo duas vezes por dia.

* Última Proclamação (Ext): Quando um illumiano morre, seu corpo libera a linguagem illumiana armazenada dentro dele. Por 1 rodada por Dado de Vida do illumiano, qualquer um ao alcance da audição ouve sílabas illumianas ululantes — geralmente balbucio, mas ocasionalmente uma frase profética ou uma maldição final sobre os inimigos do illumiano. O corpo do illumiano não precisa permanecer intacto para que a última proclamação ocorra. Mesmo que um illumiano sucumba a uma magia desintegrar, sua voz desencarnada ainda profere estranho balbucio por várias rodadas.

* Bônus racial de +2 em testes de resistência contra magias com o descritor sombra: A herança mágica dos illumianos está ligada ao Plano das Sombras.

* Alfabetização Superior: Illumianos são sempre alfabetizados, independentemente de sua classe de personagem. Falar Idioma é sempre uma perícia de classe para illumianos, independentemente da classe.

* Idiomas Automáticos: Comum e Illumiano. Idiomas Bônus: Qualquer, exceto idiomas secretos (como Druídico). Illumianos amam idiomas e viajam longe para aprender novos idiomas de outras raças.

* Classe Favorecida: Qualquer. Ao determinar se um illumiano multiclasse sofre penalidade de pontos de experiência, sua classe de nível mais alto não conta. (Veja XP para Personagens Multiclasse, página 60 do Livro do Jogador.) Illumianos prezam a versatilidade, e a maioria dos membros da raça são personagens multiclasse. Além disso, paladinos e monges illumianos podem deixar essas classes e retornar a elas sem penalidade."""

rows = [
    {
        "name": "Aasimar",
        "name_pt": "Aasimar",
        "description": (
            "Agraciados com um toque do sagrado, os aasimars são geralmente altos, "
            "bonitos e agradáveis em geral. Alguns têm um traço físico menor que sugere "
            "sua herança, como cabelo prateado, olhos dourados ou um olhar "
            "sobrenaturalmente intenso. A maioria dos aasimars é decididamente de "
            "tendência boa. Lutam contra causas malignas e tentam persuadir outros a "
            "fazer a coisa certa. Ocasionalmente assumem o aspecto vingativo e "
            "julgador de seu ancestral celestial, mas isso é raro. Raramente são "
            "encontrados em posições de liderança e frequentemente vivem como solitários "
            "devido à dedicação absoluta ao bem. Outros são menos fanáticos e se "
            "encaixam perfeitamente na sociedade humana normal."
        ),
        "racial_traits": (
            "* Visão no escuro 18 m.\n\n"
            "* +2 em testes de Observar e Ouvir.\n\n"
            "* ganha talentos de acordo com a classe\n\n"
            "* Luz do Dia 1/dia como conjurador de 1º nível ou um conjurador de seus "
            "níveis de classe, o que for maior.\n\n"
            "* Idiomas Automáticos: Comum, Celestial\n\n"
            "* Idiomas Bônus: Dracônico, Anão, Élfico, Gnomo, Halfling, Silvestre\n\n"
            "* Resistência a ácido 5, frio 5 e eletricidade 5"
        ),
        "combat": "",
    },
    {
        "name": "Doppelganger",
        "name_pt": "Doppelganger",
        "description": (
            "Estudiosos debatem há séculos sobre a origem dos doppelgangers. "
            "Sombrios, misteriosos e enigmáticos, esses metamorfos aprenderam há "
            "muito tempo a se integrar à sociedade humana. Por essa razão, homens e "
            "mulheres eruditos acreditam que os doppelgangers já foram humanos. Como "
            "os doppelgangers adquiriram suas habilidades únicas é desconhecido, até "
            "mesmo para eles mesmos.\n\n"
            "Doppelgangers não têm uma sociedade própria. Preenchem qualquer desejo "
            "de companhia e interação social por meio de sua associação com outras "
            "raças. Embora os doppelgangers ajam de forma independente, seguindo "
            "suas próprias motivações e objetivos, persistem rumores de um “cabal "
            "secreto” de doppelgangers anciãos que desejam nada menos que o controle "
            "do mundo. Poucas evidências corroboram esses rumores, que podem ter "
            "sido perpetuados pelos próprios doppelgangers para emprestar ainda mais "
            "mistério à reputação de sua raça."
        ),
        "racial_traits": (
            "* +2 Força, +2 Destreza, +2 Constituição, +2 Inteligência, +4 Sabedoria, "
            "+2 Carisma: Doppelgangers aprimoraram suas mentes e corpos através de "
            "séculos de imitação de formas humanoides.\n"
            "* Humanoide Monstruoso (Metamorfo): Doppelgangers são humanoides "
            "monstruosos com o subtipo metamorfo. Eles retêm esse tipo e subtipo "
            "independentemente de qualquer forma humanoide que possam assumir.\n"
            "* Médio: Como criaturas Médias, doppelgangers não têm bônus ou "
            "penalidades especiais devido ao tamanho.\n"
            "* O deslocamento terrestre base de um doppelganger é 9 m.\n"
            "* Visão no Escuro: Doppelgangers podem ver no escuro até 18 m. A visão "
            "no escuro é apenas em preto e branco, mas fora isso é como a visão "
            "normal, e doppelgangers funcionam bem sem nenhuma luz.\n"
            "* Dados de Vida Raciais: Um doppelganger começa com quatro níveis de "
            "humanoide monstruoso, que fornecem 4d8 Dados de Vida, bônus base de "
            "ataque de +4 e bônus base de testes de resistência de Fort +1, Ref +4 "
            "e Von +4\n"
            "* Perícias Raciais: Os níveis de humanoide monstruoso de um "
            "doppelganger concedem-lhe pontos de perícia iguais a 7 × (2 + "
            "modificador de Int). Suas perícias de classe são Blefar (Car), "
            "Diplomacia (Car), Disfarce (Car), Intimidar (Car), Ouvir (Sab), Sentir "
            "Motivação (Sab) e Observar (Sab).\n"
            "* Talentos Raciais: Os níveis de humanoide monstruoso de um "
            "doppelganger concedem-lhe dois talentos.\n"
            "* Bônus de armadura natural de +4: A pele do doppelganger é "
            "resiliente e resistente.\n"
            "* Bônus racial de +4 em testes de Blefar e Disfarce: Doppelgangers "
            "têm talento para a decepção. Ao usar sua habilidade mudar forma, um "
            "doppelganger recebe bônus de circunstância adicional de +10 em "
            "testes de Disfarce. Se puder ler a mente de um oponente, recebe "
            "ainda um bônus de circunstância adicional de +4 em testes de Blefar "
            "e Disfarce.\n"
            "* Detectar Pensamentos (Sob): Um doppelganger usa detectar "
            "pensamentos como a magia (nível de conjurador 18º; Von CD 13 anula). "
            "Ele pode suprimir ou retomar essa habilidade como ação livre.\n"
            "* Mudar Forma (Sob): Um doppelganger pode assumir a forma de qualquer "
            "humanoide Pequeno ou Médio. Em forma humanoide, o doppelganger perde "
            "seus ataques naturais. Um doppelganger pode permanecer em sua forma "
            "humanoide até escolher assumir uma nova. Uma mudança de forma não "
            "pode ser dissipada, mas um doppelganger reverte à sua forma natural "
            "quando morto. Uma magia ou habilidade visão da verdade revela sua "
            "forma natural.\n"
            "* Imunidades: Um doppelganger é imune a efeitos de sono e encanto.\n"
            "* Idioma Automático: Comum. Idiomas Bônus: Auran, Anão, Élfico, "
            "Gnomo, Halfling, Gigante e Terran.\n"
            "* Classe Favorecida: Ladino. A classe de ladino de um doppelganger "
            "multiclasse não conta ao determinar se ele sofre penalidade de "
            "pontos de experiência por multiclasse.\n"
            "* Ajuste de Nível: +4."
        ),
        "combat": "",
    },
    {
        "name": "Half-ogre",
        "name_pt": "Meio-ogro",
        "description": (
            "Meio-ogros são mais altos que humanos ou meio-orcs, mas não tão altos "
            "quanto ogros. Adultos tipicamente estão mais próximos da altura e "
            "peso de um ogro do que de um humano. Sua cor de pele varia do amarelo "
            "opaco ao castanho opaco. Suas peles espessas exibem manchas de "
            "protuberâncias escuras e verrucosas, e suas cabeças são cobertas por "
            "uma madeixa de cabelo escuro."
        ),
        "racial_traits": (
            "* +6 Força, −2 Destreza, +2 Constituição, −2 Inteligência, −2 "
            "Carisma: Meio-ogros são criaturas grandes e robustas, sem grande "
            "inteligência ou refinamento.\n\n"
            "* \"Gigante\":/monsters?type=Giant: Meio-ogros são criaturas com o "
            "tipo gigante.\n\n"
            "* Grande: Como criaturas Grandes, meio-ogros sofrem penalidade de −1 "
            "na Classe de Armadura e penalidade de −1 em todas as jogadas de "
            "ataque. Também têm alcance de 3 m.\n\n"
            "* O deslocamento terrestre base de um meio-ogro é 9 m.\n\n"
            "* Visão no Escuro: Meio-ogros podem ver no escuro até 18 m. A visão "
            "no escuro é apenas em preto e branco, mas fora isso é como a visão "
            "normal, e meio-ogros funcionam bem sem nenhuma luz.\n\n"
            "* Armadura Natural: Meio-ogros têm armadura natural de +4 devido à "
            "pele resistente e espessa.\n\n"
            "* Idiomas Automáticos: Gigante e Comum. Idiomas Bônus: Dracônico, "
            "Gnoll, Goblin, Orc e Abissal. Meio-ogros inteligentes (que são "
            "raros) aprendem os idiomas de seus aliados ou rivais.\n\n"
            "* Classe Favorecida: Bárbaro. A classe de bárbaro de um meio-ogro "
            "multiclasse não conta ao determinar se ele sofre penalidade de "
            "pontos de experiência por multiclasse.\n\n"
            "* Ajuste de Nível +2"
        ),
        "combat": "",
    },
    {
        "name": "Illumian",
        "name_pt": "Illumiano",
        "description": (
            "Illumianos parecem com os humanos que primeiro aprenderam o Ritual "
            "das Palavras Feitas Carne — pele pálida e um pouco mais altos que a "
            "média. Mais da metade de todos os illumianos é careca, enquanto o "
            "restante tem cabelo loiro ou ruivo. Barba facial é quase "
            "inexistente.\n\n"
            "Claro, suas características mais significativas são os signos "
            "luminosos que flutuam acima de suas cabeças, orbitando "
            "incessantemente. Esses signos são descritos em detalhe abaixo.\n\n"
            "Illumianos — mesmo os pobres — favorecem o traje mais caro que "
            "podem pagar, com bordados finos, longas túnicas e capas, e "
            "múltiplas camadas. Seu traje volumoso faz os illumianos parecerem "
            "maiores e mais musculosos do que realmente são. Illumianos têm "
            "grande aversão à sujeira e se esforçam para manter suas roupas "
            "limpas, mesmo em ambiente selvagem ou masmorra.\n\n"
            "Maquiagem facial elaborada também é comum entre illumianos, "
            "particularmente os mais velhos que já acasalaram por seu cabal. "
            "Enquanto alguns humanos usam maquiagem para parecer mais "
            "atraentes, illumianos a usam pelo motivo oposto: para manter "
            "outros à distância. Quanto mais espalhafatosa e extravagante a "
            "maquiagem de um indivíduo, mais provável é que ela deseje ser "
            "deixada em paz."
        ),
        "racial_traits": ILLUMIAN_TRAITS,
        "combat": "",
    },
    {
        "name": "Mongrelfolk",
        "name_pt": "Povo-mestiço",
        "description": (
            "O povo-mestiço varia em altura de um pouco menos de 1,5 m a quase "
            "1,8 m, e pesa entre 57 e 105 kg. Sua pele varia do pálido ao escuro, "
            "talvez com subtoms cinza ou rosa, e seu cabelo varia do fino ao "
            "grosso e do preto ao loiro-branco. Geralmente têm olhos grandes "
            "verdes ou castanhos, que podem ser escuros ou pálidos ou (como "
            "frequentemente ocorre) indeterminados o bastante para parecer "
            "escuros na sombra, mas pálidos sob luz intensa. Suas orelhas são "
            "ligeiramente inclinadas para cima e terminam em pontas suaves nas "
            "extremidades superiores, e geralmente têm sobrancelhas e mandíbulas "
            "pesadas. O povo-mestiço favorece roupas simples e funcionais e "
            "raramente usa joias."
        ),
        "racial_traits": (
            "* Visão na Penumbra: O povo-mestiço pode ver o dobro da distância "
            "de um humano sob luz das estrelas, luar e condições similares de "
            "iluminação precária. Mantém a capacidade de distinguir cores e "
            "detalhes nessas condições.\n\n"
            "* Emular Raça (Ext): Devido à herança radicalmente mista, o "
            "povo-mestiço pode usar itens mágicos que só funcionam para um "
            "usuário de certa raça. Essa habilidade funciona como a função "
            "emular raça da perícia Usar Instrumento Mágico. Um membro do "
            "povo-mestiço pode emular automaticamente qualquer raça humanoide, "
            "sem necessidade de teste de perícia. Membros do povo-mestiço que "
            "tenham a perícia Usar Instrumento Mágico têm bônus racial de +4 "
            "em tentativas de emular raças não humanoides usando essa "
            "perícia.\n\n"
            "* Imitação de Som (Ext): Um membro do povo-mestiço pode imitar "
            "qualquer voz ou som que tenha ouvido. Ouvintes devem ser bem "
            "sucedidos em um teste de Von CD 16 para detectar o engodo.\n\n"
            "* Imunidade a magias de sono e efeitos mágicos similares.\n\n"
            "* Sangue Difuso: O povo-mestiço recebe bônus racial de +2 em "
            "testes de resistência contra qualquer magia que vise uma raça "
            "particular ou ignore uma raça particular, desde que a raça "
            "selecionada faça parte de sua ancestralidade geral (humano, "
            "halfling, anão, elfo, gnomo, goblin ou orc).\n\n"
            "* Bônus racial de +1 em testes de resistência contra magias ou "
            "efeitos de encantamento e magias ou efeitos de ilusão.\n\n"
            "* Bônus racial de +1 em testes de resistência contra veneno.\n\n"
            "* Bônus racial de +1 em testes de Avaliar, Escalar, Saltar, "
            "Ouvir, Furtividade, Procurar e Observar.\n\n"
            "* Bônus racial de +4 em testes de Esconder-se e Prestidigitação.\n\n"
            "* Idioma Automático: Comum. Idiomas Bônus: Qualquer.\n\n"
            "* Classe Favorecida: Ladino. A classe de ladino de um membro do "
            "povo-mestiço multiclasse não conta ao determinar se ela sofre "
            "penalidade de pontos de experiência por multiclasse."
        ),
        "combat": "",
    },
    {
        "name": "Sea Kin",
        "name_pt": "Parente do Mar",
        "description": (
            "Para um observador casual, um parente do mar parece um humano "
            "comum. Em exame mais atento, porém, as diferenças entre as raças "
            "tornam-se mais aparentes. A pele dos parentes do mar é ligeiramente "
            "brilhante e escorregadia; exsuda uma camada protetora de óleo que "
            "os mantém aquecidos e também os ajuda a se mover pela água. As "
            "mãos e pés dos parentes do mar são mais longos que os de um humano "
            "e têm membrana resistente entre os dedos das mãos e dos pés. Os "
            "olhos dos parentes do mar são negros como piche e têm uma pálpebra "
            "secundária transparente que lhes permite ver sem impedimento debaixo "
            "d'água. Seu cabelo é negro como piche ou de tom metálico — prata "
            "brilhante, ouro cintilante ou cobre dourado. O aspecto mais "
            "perturbador dos parentes do mar é a boca, que pode se abrir mais "
            "que a de um humano e é cheia de pequenas presas afiadas como "
            "agulhas, adequadas para dilacerar comida em vez de mastigá-la.\n\n"
            "Parentes do mar usam roupas feitas de elementos naturais, "
            "particularmente algas marinhas, embora amem roupas feitas por "
            "humanos e outras raças terrestres. Como passam grande quantidade "
            "de tempo em terra, parentes do mar carregam armas e equipamento "
            "semelhantes aos usados por humanoides terrestres."
        ),
        "racial_traits": (
            "* O deslocamento terrestre base de um parente do mar é 9 m. Seu "
            "deslocamento de natação base é 9 m.\n\n"
            "* Visão na Penumbra: Parentes do mar podem ver o dobro da "
            "distância de um humano sob luz das estrelas, luar e condições "
            "similares de iluminação precária. Mantêm a capacidade de "
            "distinguir cores e detalhes nessas condições.\n\n"
            "* 4 pontos de perícia extras no 1º nível e 1 ponto de perícia "
            "extra a cada nível adicional: Parentes do mar (como seus "
            "ancestrais humanos) são versáteis e capazes. (Os 4 pontos de "
            "perícia no 1º nível são adicionados como bônus, não "
            "multiplicados.)\n\n"
            "* Bônus racial de +2 em testes de Arte da Fuga: Parentes do mar "
            "secretam naturalmente um óleo escorregadio para facilitar a "
            "natação. Essa secreção também facilita escapar de restrições.\n\n"
            "* Prender a Respiração (Ext): Um parente do mar pode prender a "
            "respiração por um número de rodadas igual a 8 × sua pontuação de "
            "Constituição antes de arriscar afogamento.\n\n"
            "* Familiaridade com Armas: Parentes do mar tratam tridentes e "
            "redes como armas simples.\n\n"
            "* Dependência de Água: Um parente do mar deve imergir todo o "
            "corpo em água pelo menos uma vez por semana ou sofrer efeitos "
            "adversos. Após uma semana ter passado, um parente do mar deve "
            "fazer um teste de Constituição a cada dia daí em diante (CD 10 + "
            "1 por dia adicional) ou sofrer 1 ponto de dano de Constituição. "
            "Uma vez que um parente do mar imerja o corpo em água, ele "
            "imediatamente recupera 1d4 pontos de Constituição por hora que "
            "permanecer na água.\n\n"
            "* Classe Favorecida: Druida. A classe de druida de um parente do "
            "mar multiclasse não conta ao determinar se ele sofre penalidade "
            "de pontos de experiência por multiclasse."
        ),
        "combat": "",
    },
    {
        "name": "Sharakim",
        "name_pt": "Sharakim",
        "description": (
            "Sharakim medem entre 1,5 m e 1,8 m de altura e pesam de 64 a 125 "
            "kg. Sua pele varia do cinza claro ao negro-carvão; seu cabelo é "
            "espesso, mas não áspero, e de um negro tão profundo que parece "
            "quase azul, embora alguns sharakim ostentem mechas prateadas ou "
            "brancas. Geralmente têm olhos negro-azeviche ou cinza-ardósia, e "
            "mais raramente olhos azul-escuro ou verde-escuro. Pequenos chifres "
            "curvos protrudem de ambas as têmporas, e seus caninos inferiores "
            "são presas afiadas que se projetam além dos lábios superiores. "
            "Os narizes sharakim são geralmente curtos e arrebitados, com "
            "narinas largas.\n\n"
            "Sharakim vestem-se tão bem quanto suas circunstâncias permitem, "
            "para se distinguir dos orcs. Preferem camisas e calças bem "
            "feitas, com botas e luvas de couro macio. Muitos usam chapéus de "
            "abas largas, puxados para baixo para cobrir os chifres, enquanto "
            "outros preferem capas com capuzes profundos. Sharakim mantêm as "
            "unhas espessas aparadas, e as presas e chifres polidos. Decoram "
            "chifres e presas, esculpindo-os como marfim, capeando-os com "
            "metais preciosos ou até incrustando gemas neles. Seu cabelo é "
            "trançado ou puxado para trás e preso por um fino clipe de metal. "
            "Sharakim odeiam expor os pés e as mãos, porque ambos são "
            "desproporcionais e apresentam unhas espessas semelhantes a garras."
        ),
        "racial_traits": (
            "* +2 Força, −2 Destreza, +2 Inteligência, −2 Carisma: Sharakim "
            "são naturalmente fortes, mas seu tamanho os torna desajeitados. "
            "Sua aparência monstruosa trabalha contra eles em ambientes "
            "sociais, mas sua cultura os força a serem bem educados.\n\n"
            "* Visão no Escuro: Sharakim podem ver no escuro até 18 m. A visão "
            "no escuro é apenas em preto e branco, mas fora isso é como a "
            "visão normal, e sharakim funcionam bem sem nenhuma luz.\n\n"
            "* Bônus de armadura natural de +1: A pele sharakim é resistente "
            "e difícil de perfurar.\n\n"
            "* Afinidade com a Sombra (Ext): Sharakim nascem para a escuridão "
            "e, apesar de suas afirmações, operam melhor à noite e na sombra. "
            "Em áreas de escuridão ou iluminação sombreada, um sharakim recebe "
            "bônus racial de +2 em testes de Esconder-se, Furtividade, "
            "Procurar e Observar.\n\n"
            "* Sensibilidade à Luz (Ext): Sharakim sofrem penalidade de −1 em "
            "jogadas de ataque sob luz solar intensa ou dentro do raio de uma "
            "magia luz do dia.\n\n"
            "* Bônus racial de +1 em jogadas de ataque contra orcs (incluindo "
            "meio-orcs): Sharakim desprezam orcs e aprendem técnicas especiais "
            "de combate que lhes permitem enfrentá-los com mais eficácia.\n\n"
            "* Idioma Automático: Comum. Idiomas Bônus: Anão, Élfico, Gnomo e "
            "Orc.\n\n"
            "* Classe Favorecida: Mago. A classe de mago de um sharakim "
            "multiclasse não conta ao determinar se ele sofre penalidade de "
            "pontos de experiência por multiclasse.\n\n"
            "* Ajuste de Nível +1."
        ),
        "combat": "",
    },
    {
        "name": "Skulk",
        "name_pt": "Skulk",
        "description": (
            "Skulks medem entre 1,5 m e 1,8 m de altura e pesam de 54 a 82 kg. "
            "São completamente despidos de cabelo e usam pouca ou nenhuma "
            "roupa. É difícil determinar, à primeira vista, se um skulk é "
            "macho ou fêmea. Sua pele é geralmente cinza opaco, mas um "
            "indivíduo pode mudar sua cor a bel-prazer, de um castanho "
            "discreto a um vermelho ou amarelo gritante. Skulks são capazes "
            "de assumir qualquer tom de pele humano “natural” para se "
            "misturar melhor. Têm olhos azuis sem pupilas, independentemente "
            "da coloração da pele."
        ),
        "racial_traits": (
            "* Dados de Vida Raciais: Um skulk começa com dois níveis de "
            "humanoide, que fornecem 2d8 Dados de Vida, bônus base de ataque "
            "de +1 e bônus base de testes de resistência de Fort +0, Ref +3 "
            "e Von +0.\n\n"
            "* Perícias Raciais: Os níveis de humanoide de um skulk "
            "concedem-lhe pontos de perícia iguais a 5 × (2 + modificador de "
            "Int). Suas perícias de classe são Esconder-se (Des) e "
            "Furtividade (Des).\n\n"
            "* Talentos Raciais: Os níveis de humanoide de um skulk "
            "concedem-lhe um talento.\n\n"
            "* Bônus racial de +8 em testes de Furtividade e bônus racial de "
            "+15 em testes de Esconder-se: Skulks destacam-se em permanecer "
            "nas sombras. Esses bônus se aplicam apenas quando um skulk está "
            "usando armadura leve ou nenhuma armadura.\n\n"
            "* Não Detecção Inata (Sob): Skulks são difíceis de detectar por "
            "magias de adivinhação como clariaudiência/clarividência, "
            "localizar criatura, magias de detectar e itens como uma bola de "
            "cristal. Se uma adivinhação for tentada sobre um skulk, o "
            "conjurador da adivinhação deve ser bem-sucedido em um teste de "
            "nível de conjurador CD 20.\n\n"
            "* Camuflagem Sem Igual (Ext): Skulks podem se mover em "
            "deslocamento total (e até correr) enquanto se escondem, sem "
            "sofrer penalidades em testes de Esconder-se devido ao "
            "movimento.\n\n"
            "* Trilha Sem Rastros (Ext): A CD de qualquer teste de "
            "Sobrevivência para seguir o rastro de um skulk é aumentada em "
            "10.\n\n"
            "* Idioma Automático: Comum. Idiomas Bônus: Anão, Élfico, Gnomo, "
            "Goblin, Halfling e Orc.\n\n"
            "* Classe Favorecida: Ladino. A classe de ladino de um skulk "
            "multiclasse não conta ao determinar se ele sofre "
            "penalidade de pontos de experiência por multiclasse.\n\n"
            "* Ajuste de Nível +1."
        ),
        "combat": "",
    },
    {
        "name": "Tiefling",
        "name_pt": "Tiefling",
        "description": (
            "Tieflings parecem humanos à primeira vista, embora todos "
            "possuam um traço sobrenatural que revela sua herança infernal. "
            "No mínimo, tieflings têm um comportamento perturbador ou "
            "carregam um cheiro de enxofre, mas a maioria também possui "
            "pequenos chifres, olhos vermelhos ou dentes afiados como "
            "agulhas. Em casos extremos, tieflings podem ter uma cauda "
            "farpada ou pés fendidos. Não há dois tieflings com a mesma "
            "aparência."
        ),
        "racial_traits": (
            "* +2 Destreza, +2 Inteligência, −2 Carisma: A herança "
            "infernal dos tieflings concede-lhes agilidade e astúcia, mas "
            "outros acham sua aura sinistra inquietante.\n\n"
            "* Extraplanar (nativo): Tieflings são extraplanares nativos "
            "do Plano Material. Ao contrário de verdadeiros extraplanares, "
            "extraplanares nativos precisam comer e dormir.\n\n"
            "* Médio: Como criaturas Médias, tieflings não têm bônus ou "
            "penalidades especiais devido ao tamanho.\n\n"
            "* O deslocamento terrestre base de um tiefling é 9 m.\n\n"
            "* Visão no Escuro: Tieflings podem ver no escuro até 18 m. A "
            "visão no escuro é apenas em preto e branco, mas fora isso é "
            "como a visão normal, e tieflings funcionam bem sem nenhuma "
            "luz.\n\n"
            "* Bônus de +2 em testes de blefar e esconder-se: Tieflings "
            "são enganosos e furtivos.\n\n"
            "* Escuridão (SM): Um tiefling pode usar escuridão uma vez por "
            "dia como conjurador de 1º nível ou um conjurador de seu nível "
            "de classe, o que for maior.\n\n"
            "* Idiomas Automáticos: Comum e Infernal. Idiomas Bônus: "
            "Dracônico, Anão, Élfico, Gnomo, Goblin, Halfling e Orc.\n\n"
            "* Classe Favorecida: Ladino. A classe de ladino de um "
            "tiefling multiclasse não conta ao determinar se ela sofre "
            "penalidade de pontos de experiência por multiclasse.\n\n"
            "* Ajuste de Nível +1"
        ),
        "combat": "",
    },
    {
        "name": "Underfolk",
        "name_pt": "Povo Subterrâneo",
        "description": (
            "O povo subterrâneo é baixo e esguio, com porte semelhante ao "
            "dos elfos. Tipicamente medem entre 1,5 m e 1,65 m de altura, "
            "pesando de 45 a 68 kg. Seus olhos e orelhas são "
            "proporcionalmente maiores que os dos humanos, tendo evoluído "
            "para permitir que o povo subterrâneo veja na escuridão "
            "completa e perceba os sons mais silenciosos. O povo "
            "subterrâneo tem pelos corporais espessos para se aquecer no "
            "frio de seus túneis, e usa as madeixas tipicamente negras ou "
            "branco-prateadas longas.\n\n"
            "O povo subterrâneo depende, para sobreviver, da capacidade de "
            "se misturar ao terreno circundante. Sua pele evoluiu "
            "pigmentação especial que pode imitar os vários tons rochosos "
            "encontrados no subterrâneo, permitindo-lhes aparentemente "
            "desaparecer em uma parede próxima."
        ),
        "racial_traits": (
            "* Visão no Escuro: O povo subterrâneo pode ver no escuro até "
            "18 m. A visão no escuro é apenas em preto e branco, mas fora "
            "isso é como a visão normal, e o povo subterrâneo funciona bem "
            "sem nenhuma luz.\n\n"
            "* 4 pontos de perícia extras no 1º nível e 1 ponto de "
            "perícia extra a cada nível adicional, pois o povo subterrâneo "
            "(como seus ancestrais humanos) é versátil e capaz. (Os 4 "
            "pontos de perícia no 1º nível são adicionados como bônus, não "
            "multiplicados.)\n\n"
            "* Bônus racial de +2 em testes de Ouvir: viver como caçadores "
            "subterrâneos por gerações deu ao povo subterrâneo audição "
            "aguçada.\n\n"
            "* Familiaridade com Armas: O povo subterrâneo trata picaretas "
            "leves e pesadas como armas simples em vez de armas "
            "marciais.\n\n"
            "* Camuflagem (Ext): O povo subterrâneo pode mudar a coloração "
            "da pele à vontade para imitar o terreno circundante, "
            "concedendo-lhe bônus racial de +4 em testes de Esconder-se. "
            "Em terreno rochoso, esse bônus aumenta para +10. Essa "
            "habilidade funciona mesmo se um membro do povo subterrâneo "
            "for visto com visão no escuro, embora _visão da verdade_ "
            "anule o bônus.\n\n"
            "* Sensibilidade à Luz (Ext): O povo subterrâneo fica "
            "ofuscado sob luz solar intensa ou dentro do raio de uma "
            "magia _luz do dia_\"\":/spells/daylight-2601"
        ),
        "combat": "",
    },
]

# Normalize Illumian traits newlines to match list style with blank lines between major bullets
# Keep as-is from ILLUMIAN_TRAITS (single newlines between bullets) — ok for review.

out = {"rulebook": "Races of Destiny", "rows": rows}
(ROOT / "traducao-pt.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)

s0, s1 = rows[0], rows[3]
md = f"""# Amostra de revisão — Races of Destiny

Lote local para revisão. **Não publicar.**

## {s0['name']} → {s0['name_pt']}

### Descrição

{s0['description']}

### Traços raciais

{s0['racial_traits']}

---

## {s1['name']} → {s1['name_pt']}

### Descrição

{s1['description'][:800]}…

### Traços raciais (trecho)

{s1['racial_traits'][:1200]}…

---

**Total traduzido:** {len(rows)} raças (3 create + 7 translate-only).
"""
(ROOT / "amostra-revisao.md").write_text(md, encoding="utf-8")
print(f"OK races-of-destiny: {len(rows)} rows -> {ROOT / 'traducao-pt.json'}")
