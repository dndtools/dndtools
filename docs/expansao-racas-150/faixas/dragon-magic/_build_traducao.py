# -*- coding: utf-8 -*-
"""Build traducao-pt.json + amostra-revisao.md for Dragon Magic (local review only)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

rows = [
    {
        "name": "Deepwyrm Drow",
        "name_pt": "Drow Deepwyrm",
        "description": (
            "Dragões profundos (descritos em _Monsters of Faerûn_) estão entre os caçadores mais "
            "perigosos do Subterrâneo. Graças à capacidade de assumir forma humanoide, eles "
            "frequentemente interagem com outros habitantes desses túneis sombrios fingindo ser "
            "drow. Nesse disfarce, os dragões profundos exploram comunidades de elfos negros e "
            "forjam alianças poderosas, muitas vezes sem que os drow percebam a verdade sobre "
            "seus novos parceiros.\n\n"
            "Em alguns casos, esses relacionamentos geram descendentes meio-dragão, e essas "
            "linhagens acabam se manifestando em gerações posteriores como drow deepwyrm. Tais "
            "drow tipicamente têm porte sinuoso, com pele que apresenta reflexos castanho-avermelhados "
            "ou púrpura."
        ),
        "racial_traits": (
            "* Visão no escuro até 36 m.\n\n"
            "* Subtipo Sangue de Dragão: Drow deepwyrm possuem o subtipo sangue de dragão "
            "(veja a página 4).\n\n"
            "* Imunidade a magias de sono.\n\n"
            "* Cegueira à Luz: Exposição abrupta a luz intensa (como luz solar ou uma magia "
            "_luz do dia_\"\":/spells/daylight-2601) cega um drow deepwyrm por 1 rodada. Além "
            "disso, ele sofre penalidade de circunstância de −1 em jogadas de ataque, testes "
            "de resistência e testes quando está sob luz intensa.\n\n"
            "* Resistência a magia igual a 11 + nível de classe.\n\n"
            "* Habilidades Semelhantes a Magia: 3/dia—_detectar magia_\"\":/spells/detect-magic-2489; "
            "1/dia—_luzes dançantes_\"\":/spells/dancing-lights-2599, _escuridão_\"\":/spells/darkness-2600, "
            "_disfarçar-se_\"\":/spells/disguise-self-2666. O nível de conjurador desses efeitos é "
            "igual ao nível de personagem do drow deepwyrm.\n\n"
            "* Proficiência com Armas: Um drow deepwyrm é automaticamente proficiente com a "
            "besta de mão, o florete e a espada curta.\n\n"
            "* Bônus racial de +2 em testes de Blefar, Ouvir, Procurar e Observar. Um drow "
            "deepwyrm que apenas passe a até 1,5 m de uma porta secreta ou oculta tem direito "
            "a um teste de Procurar para notá-la como se estivesse ativamente procurando."
        ),
        "combat": "",
    },
    {
        "name": "Deepwyrm Half-Drow",
        "name_pt": "Meio-drow Deepwyrm",
        "description": (
            "Dragões profundos (descritos em _Monsters of Faerûn_) estão entre os caçadores mais "
            "perigosos do Subterrâneo. Graças à capacidade de assumir forma humanoide, eles "
            "frequentemente interagem com outros habitantes desses túneis sombrios fingindo ser "
            "drow. Nesse disfarce, os dragões profundos exploram comunidades de elfos negros e "
            "forjam alianças poderosas, muitas vezes sem que os drow percebam a verdade sobre "
            "seus novos parceiros.\n\n"
            "Em alguns casos, esses relacionamentos geram descendentes meio-dragão, e essas "
            "linhagens acabam se manifestando em gerações posteriores como drow deepwyrm. Tais "
            "drow tipicamente têm porte sinuoso, com pele que apresenta reflexos castanho-avermelhados "
            "ou púrpura.\n\n"
            "Fora isso, exceto conforme indicado abaixo, meio-drow deepwyrm são idênticos aos "
            "\"meio-drow\":/races/half-drow-111 descritos em _Races of Faerun_\"\":/rulebooks/races-of-faerun."
        ),
        "racial_traits": (
            "* Visão no escuro até 18 m.\n\n"
            "* Subtipo Sangue de Dragão: Meio-drow deepwyrm possuem o subtipo sangue de dragão "
            "(veja a página 4).\n\n"
            "* Sangue Drow: Para todas as habilidades especiais e efeitos, um meio-drow é "
            "considerado um drow.\n\n"
            "* Imunidade a magias de sono e efeitos mágicos similares.\n\n"
            "* Habilidades Semelhantes a Magia: 3/dia—_detectar magia_\"\":/spells/detect-magic-2489; "
            "1/dia—_disfarçar-se_\"\":/spells/disguise-self-2666. O nível de conjurador desses efeitos "
            "é igual ao nível de personagem do meio-drow deepwyrm.\n\n"
            "* Bônus racial de +1 em testes de \"Ouvir\":/skills/listen, \"Procurar\":/skills/search e "
            "\"Observar\":/skills/spot.\n\n"
            "* Bônus racial de +2 em testes de \"Blefar\":/skills/bluff e \"Obter Informação\":/skills/gather-information."
        ),
        "combat": "",
    },
    {
        "name": "Fireblood Dwarf",
        "name_pt": "Anão Sangue de Fogo",
        "description": (
            "Todos os anões cavam a terra para fazer seus lares, mas poucos escavam tão fundo "
            "quanto o antigo clã Sangue de Fogo. Especialmente afeiçoados a usar vulcões "
            "dormentes como entradas de suas moradas, esses anões seguiram trilhas e túneis "
            "vulcânicos em busca de maior acesso às profundezas do mundo. Infelizmente, isso "
            "levou a um encontro horrível com um ninho de dragões vermelhos. Indignados com a "
            "intrusão, os dragões gananciosos escravizaram o clã inteiro. Em vez de minerar ouro "
            "e gemas pelo amor à beleza e à criação, os anões agora labutavam para os dragões.\n\n"
            "Com o tempo, os anões do clã Sangue de Fogo começaram a adquirir certos traços que "
            "os diferenciavam dos demais de sua espécie. Ninguém sabe se isso se deveu a "
            "cruzamentos com dragões, mutação natural ou um efeito mágico. O resultado, porém, "
            "é um ramo da raça anã singularmente adaptado a altas temperaturas — e a combater "
            "a linhagem dracônica.\n\n"
            "O clã Sangue de Fogo conquistou sua liberdade há muito tempo, mas o ódio aos "
            "dragões vermelhos (e, por extensão, aos dragões malignos em geral) ainda arde em "
            "suas almas. Descendentes desses anões se casaram com outras famílias anãs, "
            "espalhando a linhagem por muitos clãs. Assim, um anão sangue de fogo moderno pode "
            "nascer de quaisquer pais anões. Anões sangue de fogo parecem muito com anões "
            "padrão, mas têm pele escura castanho-avermelhada. A maioria é careca e tem apenas "
            "o mais tênue dos barbas; a proximidade com as chamas nas profundezas de seus lares "
            "vulcânicos tende a queimar o excesso de cabelo."
        ),
        "racial_traits": (
            "* O deslocamento terrestre base de um anão sangue de fogo é 6 m. No entanto, anões "
            "sangue de fogo podem se mover a esse deslocamento mesmo quando usam armadura média "
            "ou pesada ou cujo deslocamento é reduzido nessas condições).\n\n"
            "* Visão no escuro 18 m.\n\n"
            "* Esquiva Dracônica: Anões sangue de fogo recebem bônus de esquiva de +4 na Classe "
            "de Armadura contra criaturas do tipo dragão. Em memória de seus ancestrais, anões "
            "sangue de fogo treinam desde cedo para evitar ataques surpresa de dragões "
            "traiçoeiros. Sempre que um anão sangue de fogo perde seu bônus de Destreza (se "
            "houver) na Classe de Armadura, como quando está desprevenido, ele também perde "
            "esse bônus de esquiva.\n\n"
            "* Subtipo Sangue de Dragão: Anões sangue de fogo possuem o subtipo sangue de "
            "dragão (veja a página 4).\n\n"
            "* Resistência a Fogo 5: Anões sangue de fogo têm tolerância excepcional a calor e "
            "fogo, herdada de seus antepassados escravizados.\n\n"
            "* Estabilidade: Anões sangue de fogo são excepcionalmente estáveis sobre os pés. "
            "Um anão sangue de fogo recebe bônus de +4 em testes de habilidade feitos para "
            "resistir a ser empurrado ou derrubado quando está no chão (mas não quando está "
            "escalando, voando, montado ou de outro modo sem estar firmemente no chão).\n\n"
            "* Sensibilidade à Pedra: Esta habilidade concede a um anão sangue de fogo bônus "
            "racial de +2 em testes de Procurar para notar trabalho em pedra incomum, como "
            "paredes deslizantes, armadilhas de pedra, construção nova (mesmo quando feita para "
            "combinar com a antiga), superfícies de pedra inseguras, tetos de pedra instáveis e "
            "similares. Algo que não seja pedra, mas esteja disfarçado como pedra, também conta "
            "como trabalho em pedra incomum. Um anão sangue de fogo que apenas se aproxime a "
            "até 3 m de trabalho em pedra incomum pode fazer um teste de Procurar como se "
            "estivesse procurando ativamente, e um anão sangue de fogo pode usar a perícia "
            "Procurar para encontrar armadilhas de pedra como um ladino. Um anão sangue de fogo "
            "também pode intuir a profundidade, sentindo sua profundidade aproximada sob a terra "
            "tão naturalmente quanto um humano sente qual direção é para cima. Anões sangue de "
            "fogo têm um sexto sentido para trabalho em pedra, uma aptidão inata que têm "
            "oportunidade de praticar e aprimorar em seus lares subterrâneos.\n\n"
            "* Familiaridade com Armas: Anões sangue de fogo podem tratar machados de guerra "
            "anões e urgroshes anões como armas marciais, em vez de armas exóticas.\n\n"
            "* Bônus racial de +1 em jogadas de ataque contra orcs (incluindo meio-orcs) e "
            "goblinoides (incluindo goblins, hobgoblins e bugbears): Anões sangue de fogo são "
            "treinados em técnicas especiais de combate que lhes permitem enfrentar seus "
            "inimigos comuns com mais eficácia.\n\n"
            "* Bônus racial de +2 em testes de Avaliar relacionados a itens de pedra ou metal: "
            "Anões sangue de fogo conhecem itens valiosos de todos os tipos, especialmente os "
            "feitos de pedra ou metal.\n\n"
            "* Bônus racial de +2 em testes de Ofício relacionados a pedra ou metal: Anões "
            "sangue de fogo são especialmente capazes com trabalhos em pedra e metal.\n\n"
            "* Bônus racial de +2 em testes de resistência contra magias e efeitos semelhantes "
            "a magia: Anões sangue de fogo têm resistência inata a magias."
        ),
        "combat": "",
    },
    {
        "name": "Forestlord Elf",
        "name_pt": "Elfo Senhor da Floresta",
        "description": (
            "Como a maioria das raças silvestres, os elfos estão em sintonia com o mundo "
            "natural, e essa sintonia também se estende à linhagem dracônica. Em tempos "
            "antigos, certas tribos élficas firmaram pactos com poderosos dragões verdes, que "
            "por sua vez usaram sua magia para impregnar os elfos com novas e estranhas "
            "habilidades. Embora os elfos senhores da floresta não adorassem esses dragões "
            "malignos, os dois grupos elaboraram acordos de paz que permanecem em vigor até "
            "hoje, muito depois da morte daqueles que forjaram os tratados.\n\n"
            "Qualquer descendente de um elfo senhor da floresta (incluindo meio-elfos) também "
            "pode ser um elfo senhor da floresta, mesmo que nunca tenha concordado com os "
            "pactos antigos. Contudo, os traços de senhor da floresta são imprevisíveis, e "
            "ninguém tem certeza se se manifestarão em qualquer criança élfica ou meio-elfa.\n\n"
            "Elfos senhores da floresta são facilmente distinguíveis dos \"elfos\":/races/elf-2 "
            "padrão por sua pele verde lisa, semelhante à cor das escamas de um dragão verde. "
            "A maioria também tem cabelo verde, embora ocasionalmente varie do castanho ao "
            "branco."
        ),
        "racial_traits": (
            "* Perícias de Classe: \"Esconder-se\":/skills/hide é uma perícia de classe para "
            "elfos senhores da floresta.\n\n"
            "* Subtipo Sangue de Dragão: Elfos senhores da floresta possuem o subtipo sangue "
            "de dragão (veja a página 4).\n\n"
            "* Pacto do Senhor da Floresta: Qualquer elfo senhor da floresta que ataque ou de "
            "outro modo tente ferir um dragão verde perde sua habilidade caminhar pelas árvores "
            "por 24 horas. Durante esse tempo, o personagem também sofre penalidade de −1 em "
            "jogadas de ataque, nível de conjurador ou nível de manifestador, e testes de "
            "resistência.\n\n"
            "* Imunidade a magias e efeitos de sono.\n\n"
            "* Visão na penumbra.\n\n"
            "* Caminhar pelas Árvores (Sob): Um elfo senhor da floresta pode se transportar "
            "entre árvores de modo muito semelhante ao que dríades e druidas conseguem. Uma "
            "vez por dia, um elfo senhor da floresta pode entrar em uma árvore ao tocá-la como "
            "ação de movimento; uma vez dentro da árvore, ele se transporta instantaneamente "
            "para qualquer outra árvore a até 18 m. O elfo senhor da floresta aparece em um "
            "quadrado adjacente à segunda árvore no início de seu próximo turno. Quando um "
            "elfo senhor da floresta atinge 5 Dados de Vida, e a cada 5 DV adicionais "
            "daí em diante, ele ganha um uso adicional dessa habilidade por dia.\n\n"
            "* Bônus racial de +2 em testes de \"Ouvir\":/skills/listen, \"Procurar\":/skills/search e "
            "\"Observar\":/skills/spot. Um elfo senhor da floresta que apenas passe a até 1,5 m "
            "de uma porta secreta ou oculta tem direito a um teste de Procurar para notá-la "
            "como se estivesse ativamente procurando."
        ),
        "combat": "",
    },
    {
        "name": "Forestlord Half-Elf",
        "name_pt": "Meio-elfo Senhor da Floresta",
        "description": (
            "Como a maioria das raças silvestres, os elfos estão em sintonia com o mundo "
            "natural, e essa sintonia também se estende à linhagem dracônica. Em tempos "
            "antigos, certas tribos élficas firmaram pactos com poderosos dragões verdes, que "
            "por sua vez usaram sua magia para impregnar os elfos com novas e estranhas "
            "habilidades. Embora os elfos senhores da floresta não adorassem esses dragões "
            "malignos, os dois grupos elaboraram acordos de paz que permanecem em vigor até "
            "hoje, muito depois da morte daqueles que forjaram os tratados.\n\n"
            "Qualquer descendente de um elfo senhor da floresta (incluindo meio-elfos) também "
            "pode ser um elfo senhor da floresta, mesmo que nunca tenha concordado com os "
            "pactos antigos. Contudo, os traços de senhor da floresta são imprevisíveis, e "
            "ninguém tem certeza se se manifestarão em qualquer criança élfica ou meio-elfa.\n\n"
            "Meio-elfos senhores da floresta são facilmente distinguíveis dos meio-elfos "
            "padrão por sua pele verde lisa, semelhante à cor das escamas de um dragão verde. "
            "A maioria também tem cabelo verde, embora ocasionalmente varie do castanho ao "
            "branco."
        ),
        "racial_traits": (
            "* Perícias de Classe: \"Esconder-se\":/skills/hide é uma perícia de classe para "
            "meio-elfos senhores da floresta.\n\n"
            "* Subtipo Sangue de Dragão: Meio-elfos senhores da floresta possuem o subtipo "
            "sangue de dragão (veja a página 4).\n\n"
            "* Sangue Élfico: Para todos os efeitos relacionados a raça, um meio-elfo senhor "
            "da floresta é considerado um \"elfo\":/races/elf-2. Meio-elfos senhores da floresta, "
            "por exemplo, são tão vulneráveis a efeitos especiais que afetam \"elfos\":/races/elf-2 "
            "quanto seus ancestrais \"elfos\":/races/elf-2, e podem usar itens mágicos utilizáveis "
            "apenas por elfos. (Veja o _Monster Manual_ para mais informações sobre elfos, e o "
            "Livro do Mestre para mais sobre itens mágicos.)\n\n"
            "* Pacto do Senhor da Floresta: Qualquer meio-elfo senhor da floresta que ataque "
            "ou de outro modo tente ferir um dragão verde perde sua habilidade caminhar pelas "
            "árvores por 24 horas. Durante esse tempo, o personagem também sofre penalidade "
            "de −1 em jogadas de ataque, nível de conjurador ou nível de manifestador, e "
            "testes de resistência.\n\n"
            "* Imunidade a magias de sono e efeitos mágicos similares.\n\n"
            "* Visão na Penumbra: Um meio-elfo senhor da floresta pode ver o dobro da "
            "distância de um humano sob luz das estrelas, luar, luz de tocha e condições "
            "similares de iluminação precária. Ele mantém a capacidade de distinguir cores e "
            "detalhes nessas condições.\n\n"
            "* Caminhar pelas Árvores (Sob): Um meio-elfo senhor da floresta pode se "
            "transportar entre árvores de modo muito semelhante ao que dríades e druidas "
            "conseguem. Uma vez por dia, um meio-elfo senhor da floresta pode entrar em uma "
            "árvore ao tocá-la como ação de movimento; uma vez dentro da árvore, ele se "
            "transporta instantaneamente para qualquer outra árvore a até 18 m. O meio-elfo "
            "senhor da floresta aparece em um quadrado adjacente à segunda árvore no início "
            "de seu próximo turno. Quando um meio-elfo senhor da floresta atinge 5 Dados de "
            "Vida, e a cada 5 DV adicionais daí em diante, ele ganha um uso adicional dessa "
            "habilidade por dia.\n\n"
            "* Bônus racial de +1 em testes de \"Ouvir\":/skills/listen, \"Procurar\":/skills/search e "
            "\"Observar\":/skills/spot."
        ),
        "combat": "",
    },
    {
        "name": "Frostblood Half-Orc",
        "name_pt": "Meio-orc Sangue Gélido",
        "description": (
            "Vindos do norte gélido e entre os guerreiros mais selvagens, os orcs sangue "
            "gélido traçam suas origens a caçadores bárbaros que tanto reverenciavam quanto "
            "caçavam dragões brancos. Em tempos antigos, algumas tribos orcs primitivas "
            "consideravam os dragões brancos a presa suprema no brutal reino de gelo de sua "
            "terra natal, altamente valorizados devido à escassez de outras recompensas. "
            "Quando batedores avistavam um dragão branco, os guerreiros mais ferozes das "
            "tribos reuniam-se para expedições de caça que duravam semanas ou meses, após as "
            "quais voltavam para casa com a carcaça do dragão — ou não voltavam. Guerreiros "
            "vitoriosos realizavam rituais nos quais bebiam o sangue do dragão branco que "
            "mataram, um processo que de algum modo alterou sua raça ao longo das gerações e "
            "os impregnou com a essência das próprias criaturas que caçavam. Alguns meio-orcs "
            "também exibem esses traços.\n\n"
            "Meio-orcs sangue gélido modernos ainda vêm do norte, mas desde então se juntaram "
            "ao restante da civilização, ainda que apenas como forasteiros. Têm pele branca "
            "pálida e olhos felinos, com cabelo branco ou cinza ralo que cresce rapidamente."
        ),
        "racial_traits": (
            "* Visão no escuro 18 m.\n\n"
            "* Subtipo Sangue de Dragão: Meio-orcs sangue gélido possuem o subtipo sangue de "
            "dragão (veja a página 4).\n\n"
            "* Vigor: Meio-orcs sangue gélido têm \"Vigor\":/feats/players-handbook-v35--6/endurance--863/ "
            "como talento bônus. Se um meio-orc sangue gélido mais tarde receber "
            "\"Vigor\":/feats/players-handbook-v35--6/endurance--863/ como talento bônus, ele "
            "pode selecionar qualquer outro talento para o qual se qualifique.\n\n"
            "* Sangue Orc: Para todos os efeitos relacionados a raça, um meio-orc sangue "
            "gélido é considerado um \"orc\":/races/orc-8.\n\n"
            "* Resistência a Frio 10: Como seus ancestrais ingeriram o sangue de grandes "
            "dragões brancos, todos os meio-orcs sangue gélido são naturalmente resistentes a "
            "dano de ataques baseados em frio.\n\n"
            "* Vulnerabilidade a Fogo: Meio-orcs sangue gélido compartilham a vulnerabilidade "
            "do dragão branco a ataques baseados em fogo."
        ),
        "combat": "",
    },
    {
        "name": "Frostblood Orc",
        "name_pt": "Orc Sangue Gélido",
        "description": (
            "Vindos do norte gélido e entre os guerreiros mais selvagens, os orcs sangue "
            "gélido traçam suas origens a caçadores bárbaros que tanto reverenciavam quanto "
            "caçavam dragões brancos. Em tempos antigos, algumas tribos orcs primitivas "
            "consideravam os dragões brancos a presa suprema no brutal reino de gelo de sua "
            "terra natal, altamente valorizados devido à escassez de outras recompensas. "
            "Quando batedores avistavam um dragão branco, os guerreiros mais ferozes das "
            "tribos reuniam-se para expedições de caça que duravam semanas ou meses, após as "
            "quais voltavam para casa com a carcaça do dragão — ou não voltavam. Guerreiros "
            "vitoriosos realizavam rituais nos quais bebiam o sangue do dragão branco que "
            "mataram, um processo que de algum modo alterou sua raça ao longo das gerações e "
            "os impregnou com a essência das próprias criaturas que caçavam. Alguns meio-orcs "
            "também exibem esses traços.\n\n"
            "Orcs sangue gélido modernos ainda vêm do norte, mas desde então se juntaram ao "
            "restante da civilização, ainda que apenas como forasteiros. Têm pele branca "
            "pálida e olhos felinos, com cabelo branco ou cinza ralo que cresce rapidamente."
        ),
        "racial_traits": (
            "* Visão no escuro 18 m.\n\n"
            "* Subtipo Sangue de Dragão: Orcs sangue gélido possuem o subtipo sangue de "
            "dragão (veja a página 4).\n\n"
            "* Vigor: Orcs sangue gélido têm \"Vigor\":/feats/players-handbook-v35--6/endurance--863/ "
            "como talento bônus. Se um orc sangue gélido mais tarde receber "
            "\"Vigor\":/feats/players-handbook-v35--6/endurance--863/ como talento bônus, ele "
            "pode selecionar qualquer outro talento para o qual se qualifique.\n\n"
            "* Sensibilidade à Luz: Orcs ficam ofuscados sob luz solar intensa ou dentro do "
            "raio de uma magia \"luz do dia\":/spells/players-handbook-v35--6/daylight--2601/.\n\n"
            "* Resistência a Frio 10: Como seus ancestrais ingeriram o sangue de grandes "
            "dragões brancos, todos os orcs sangue gélido são naturalmente resistentes a dano "
            "de ataques baseados em frio.\n\n"
            "* Vulnerabilidade a Fogo: Orcs sangue gélido compartilham a vulnerabilidade do "
            "dragão branco a ataques baseados em fogo."
        ),
        "combat": "",
    },
    {
        "name": "Glimmerskin Halfling",
        "name_pt": "Halfling Pele-Cintilante",
        "description": (
            "Dragões dourados odeiam a injustiça e o jogo sujo, mas poucas coisas os irritam "
            "mais do que a tirania dos fortes sobre os fracos — ou os pequenos. Quando o "
            "território de um dragão dourado inclui ou fica perto de uma aldeia de halflings, "
            "o dragão quietamente se nomeia protetor do povoado, guardando-o de ameaças "
            "grandes demais para os \"halflings\":/races/halfling-15 derrotarem. Raramente os "
            "aldeões ficam sabendo dos perigos que nunca se concretizam, e ainda mais "
            "raramente descobrem a verdadeira identidade de seu guardião.\n\n"
            "O dragão frequentemente caminha entre seus protegidos, aparecendo como um "
            "viajante, um animal inofensivo ou um halfling recém-chegado que busca se "
            "estabelecer na aldeia. Embora quaisquer relacionamentos sérios que resultem "
            "sejam de curta duração (do ponto de vista do dragão), os descendentes de tais "
            "uniões carregam sinais de herança dracônica por muitas gerações.\n\n"
            "Halflings pele-cintilante tipicamente têm um brilho dourado e quente na "
            "complexão, e seus olhos inevitavelmente exibem flecks metálicos de ouro. "
            "Comumente demonstram traços de nobreza e bravura, enfrentando ameaças de "
            "qualquer natureza."
        ),
        "racial_traits": (
            "* Perícias de Classe: \"Cura\":/skills/heal é uma perícia de classe para "
            "halflings pele-cintilante.\n\n"
            "* Subtipo Sangue de Dragão: Halflings pele-cintilante possuem o subtipo sangue "
            "de dragão (veja a página 4).\n\n"
            "* Tamanho Pequeno. Bônus de +1 na Classe de Armadura, bônus de +1 em jogadas de "
            "ataque, bônus de +4 em testes de \"Esconder-se\":/skills/hide, penalidade de −4 em "
            "testes de agarrar, limites de levantamento e carga ¾ dos de personagens Médios.\n\n"
            "* Toque da Sorte: Uma vez por dia, um halfling pele-cintilante pode conceder a si "
            "mesmo ou a qualquer aliado a até 9 m um bônus de sorte de +2 em um único teste "
            "de resistência. Usar essa habilidade é uma ação imediata e deve ser anunciado "
            "antes da rolagem.\n\n"
            "* Bônus racial de +1 em todos os testes de resistência.\n\n"
            "* Bônus racial de +1 em jogadas de ataque com armas de arremesso e fundas.\n\n"
            "* Bônus de moral de +2 em testes de resistência contra medo. Esse bônus se "
            "acumula com o bônus de +1 do halfling pele-cintilante em testes de resistência "
            "em geral.\n\n"
            "* Bônus racial de +2 em testes de \"Escalar\":/skills/climb, \"Ouvir\":/skills/listen e "
            "\"Saltar\":/skills/jump."
        ),
        "combat": "",
    },
    {
        "name": "Silverbrow Human",
        "name_pt": "Humano Sobrancelha Prateada",
        "description": (
            "Dragões prateados apreciam a forma humanoide e desfrutam de muitos dos mesmos "
            "prazeres diários que os humanos. Há muito tempo, comunidades humanas acolheram "
            "dragões prateados disfarçados em suas aldeias, sem saber a verdade sobre seus "
            "novos vizinhos. Nessas comunidades, muitas vezes isoladas e pequenas, crianças "
            "meio-dragão tornaram-se comuns à medida que os visitantes dracônicos se casavam "
            "com seus amigos humanos. Os progenitores prateados esforçaram-se muito para "
            "esconder seus filhos do restante do mundo, citando “maldições” ou “deformidades” "
            "como desculpa para suas diferenças físicas. Apesar da descoberta ocasional, "
            "conseguiram ocultar sua prole mestiça tempo suficiente para ensiná-los a assumir "
            "forma humanoide magicamente. Essas crianças, por sua vez, tornaram-se membros da "
            "comunidade, e assim se seguiram geração após geração com o sangue misturado de "
            "humanos e dragões prateados.\n\n"
            "Com o tempo, as características físicas abertamente dracônicas desvaneceram, "
            "deixando crianças de aparência humana com linhagens de dragão prateado. Por fim, "
            "os próprios dragões partiram dessas comunidades, deixando para trás uma forte "
            "herança dracônica — uma mecha prateada ou reflexos no cabelo — e passaram a ser "
            "conhecidos como humanos sobrancelha prateada."
        ),
        "racial_traits": (
            "* Aptidão para Disfarce: Humanos sobrancelha prateada têm bônus racial de +2 em "
            "testes de Disfarce, e Disfarce é sempre considerada uma perícia de classe. A "
            "necessidade de seus ancestrais de guardar suas identidades contra aqueles que os "
            "temiam ou odiavam tornou-se segunda natureza para os humanos sobrancelha "
            "prateada.\n\n"
            "* Subtipo Sangue de Dragão: Humanos sobrancelha prateada possuem o subtipo "
            "sangue de dragão (veja a página 4).\n\n"
            "* Queda Suave (SM): Um humano sobrancelha prateada pode usar "
            "_queda suave_\"\":/spells/feather-fall-2813 uma vez por dia, mais uma vez "
            "adicional por dia a cada 5 Dados de Vida que possuir.\n\n"
            "* 1 talento extra no 1º nível, porque humanos sobrancelha prateada dominam "
            "rapidamente tarefas especializadas e são variados em seus talentos."
        ),
        "combat": "",
    },
    {
        "name": "Stonehunter Gnome",
        "name_pt": "Gnomo Caçador de Pedra",
        "description": (
            "Uma das poucas raças consideradas companheiras fiéis de qualquer tipo de drake, "
            "os gnomos caçadores de pedra são o povo favorecido dos dragões de cobre. Como o "
            "amor dos dragões de cobre por brincadeiras, travessuras, charadas e enigmas "
            "combina bem com a visão de mundo dos gnomos, não é surpresa que os dragões se "
            "associem à raça menor. Os gnomos que retribuem esse sentimento são conhecidos "
            "como caçadores de pedra, um apelido derivado do fato de que as duas raças "
            "frequentemente se encontram para caçar juntas. De fato, dragões de cobre muitas "
            "vezes fazem seus covis sob aldeias de gnomos caçadores de pedra. Ao longo das "
            "gerações, os gnomos tornam-se mais semelhantes a dragões na aparência, enquanto "
            "os dragões ficam mais afeiçoados aos mortais.\n\n"
            "Gnomos caçadores de pedra têm pele muito escura que assume brilho cobre sob a "
            "luz do sol. Constroem seus lares em colinas rochosas, perto do ambiente "
            "favorecido de seus aliados dracônicos, e são renomados por suas habilidades de "
            "caça e pela extravagância de suas festas e celebrações."
        ),
        "racial_traits": (
            "* Subtipo Sangue de Dragão: Gnomos caçadores de pedra possuem o subtipo sangue "
            "de dragão (veja a página 4).\n\n"
            "* Percepção do Caçador: Como frequentes companheiros de caça de grandes dragões "
            "de cobre, gnomos caçadores de pedra rapidamente desenvolvem as perícias "
            "necessárias para rastrear suas presas. Têm bônus racial de +2 em testes de "
            "\"Escalar\":/skills/climb e \"Sobrevivência\":/skills/survival como resultado de sua "
            "criação.\n\n"
            "* Visão na penumbra.\n\n"
            "* Tamanho Pequeno. Bônus de +1 na Classe de Armadura, bônus de +1 em jogadas de "
            "ataque, bônus de +4 em testes de \"Esconder-se\":/skills/hide, penalidade de −4 em "
            "testes de agarrar, limites de levantamento e carga ¾ dos de personagens Médios.\n\n"
            "* Habilidades Semelhantes a Magia: 1/dia—_falar com animais_\"\":/spells/speak-with-animals-2515 "
            "(apenas mamíferos escavadores, duração 1 minuto). Um gnomo com pontuação de "
            "Carisma de pelo menos 10 também tem as seguintes habilidades semelhantes a "
            "magia: 1/dia—_luzes dançantes_\"\":/spells/dancing-lights-2599, "
            "_som fantasma_\"\":/spells/ghost-sound-2670, "
            "_prestidigitação_\"\":/spells/prestidigitation-2901. Nível de conjurador 1º; CD do "
            "teste de resistência 10 + modificador de Carisma do gnomo caçador de pedra + "
            "nível da magia.\n\n"
            "* Familiaridade com Armas: Gnomos caçadores de pedra podem tratar martelos de "
            "gancho gnomos como armas marciais em vez de armas exóticas.\n\n"
            "* Bônus racial de +1 em jogadas de ataque contra kobolds e goblinoides "
            "(incluindo goblins, hobgoblins e bugbears).\n\n"
            "* Bônus racial de +2 em testes de \"Ofício\":/skills/craft (alquimia).\n\n"
            "* Bônus racial de +2 em testes de \"Ouvir\":/skills/listen.\n\n"
            "* Bônus de esquiva de +4 na Classe de Armadura contra criaturas do tipo gigante "
            "(como ogros, trolls e gigantes das colinas)."
        ),
        "combat": "",
    },
    {
        "name": "Sunscorch Hobgoblin",
        "name_pt": "Hobgoblin Queima-Sol",
        "description": (
            "Hobgoblins frequentemente se aliam a dragões poderosos, fornecendo ao drake "
            "tesouro e às vezes um covil em troca de assistência em batalha. De todos os "
            "dragões cromáticos, os dragões azuis são os aliados hobgoblin mais comuns. Seus "
            "territórios frequentemente se sobrepõem, com os hobgoblins se estabelecendo em "
            "terras acidentadas ou quebradas adjacentes a desertos controlados por dragões "
            "azuis, e ambas as raças reconhecem que alianças são mais produtivas do que "
            "rivalidades. Azuis poderosos frequentemente “adotam” uma tribo próxima de "
            "hobgoblins, enquanto histórias contam de tribos que criam dragões azuis "
            "filhotes até a idade adulta ao longo de muitas gerações.\n\n"
            "Embora relacionamentos físicos entre as duas raças sejam incomuns, os "
            "sacerdotes da tribo Queima-Sol de hobgoblins desenvolveram rituais divinos que "
            "lhes permitiram assumir características dracônicas. A tribo original há muito "
            "desapareceu, mas os traços criados por esses rituais permanecem na raça "
            "hobgoblin. O nascimento de um hobgoblin queima-sol é considerado um poderoso "
            "presságio, embora prenuncie grande fortuna ou maus augúrios dependa de quão "
            "ameaçados os líderes da tribo se sintam com a nova chegada.\n\n"
            "Hobgoblins queima-sol parecem muito com seus semelhantes, exceto pelos "
            "brilhantes olhos azul-celeste. Exibem astúcia e paciência excepcionais, mas "
            "frequentemente compartilham a vaidade dos dragões azuis. Têm amor natural ao "
            "poder: quando um hobgoblin queima-sol não está liderando uma banda de guerra ou "
            "tribo, é provável que seja a voz da sabedoria por trás de seu líder."
        ),
        "racial_traits": (
            "* Visão no escuro até 18 m.\n\n"
            "* Subtipo Sangue de Dragão: Hobgoblins queima-sol possuem o subtipo sangue de "
            "dragão (veja a página 4).\n\n"
            "* Hobgoblins queima-sol estão acostumados aos perigos ambientais do lar dos "
            "dragões azuis. Têm bônus racial de +2 em testes de resistência de Fortitude "
            "para evitar dano não letal por calor (veja Perigos de Calor, LDM 303)\n\n"
            "* Hobgoblins queima-sol têm bônus racial de +2 em testes de "
            "\"Blefar\":/skills/bluff devido à aptidão natural para enganar seus inimigos.\n\n"
            "* Bônus racial de +4 em testes de \"Furtividade\":/skills/move-silently."
        ),
        "combat": "",
    },
    {
        "name": "Viletooth Lizardfolk",
        "name_pt": "Homem-lagarto Dente-Torpe",
        "description": (
            "Muitas tribos de homens-lagarto forjam alianças com dragões negros porque "
            "compartilham habitats semelhantes. Ao longo das gerações, algumas tribos passam "
            "a adorar esses dragões, e essa relação próxima frequentemente resulta em "
            "mistura das linhagens. O legado desses dragões ainda permanece hoje. Em alguns "
            "casos, tribos inteiras compartilham essa linhagem, enquanto em outros ela se "
            "manifesta aleatoriamente entre homens-lagarto padrão. Seja como for, esses "
            "indivíduos são conhecidos como homens-lagarto dente-torpe.\n\n"
            "Homens-lagarto dente-torpe são magros ou até esqueléticos em comparação com "
            "outros de sua espécie. Sempre têm manchas de escamas negras, e alguns têm "
            "peles de ébano puro. Homens-lagarto dente-torpe têm olhos grandes e "
            "frequentemente crescem chifres curtos e curvos semelhantes aos de seus "
            "ancestrais dracônicos."
        ),
        "racial_traits": (
            "* Mordida Ácida (Sob): O ataque de mordida de um homem-lagarto dente-torpe "
            "causa 1d6 pontos de dano de ácido além de seu dano normal.\n\n"
            "* Perícias de Classe: Furtividade é uma perícia de classe para homens-lagarto "
            "dente-torpe.\n\n"
            "* Subtipo Sangue de Dragão: Homens-lagarto dente-torpe possuem o subtipo "
            "sangue de dragão (veja a página 4).\n\n"
            "* Armas Naturais: 2 garras (1d4) e mordida (1d4).\n\n"
            "* Talentos Raciais: Os níveis de humanoide de um homem-lagarto dente-torpe "
            "concedem-lhe um talento.\n\n"
            "* Dados de Vida Raciais: Um homem-lagarto dente-torpe começa com dois níveis "
            "de humanoide, que fornecem 2d8 Dados de Vida, bônus base de ataque de +1 e "
            "bônus base de testes de resistência de Fort +0, Ref +3 e Von +0.\n\n"
            "* Perícias Raciais: Os níveis de humanoide de um homem-lagarto dente-torpe "
            "concedem-lhe pontos de perícia iguais a 5 × (2 + modificador de Int, mínimo 1). "
            "Suas perícias de classe são Equilíbrio, Saltar e Natação. Homens-lagarto "
            "dente-torpe têm bônus racial de +4 em testes de Equilíbrio, Saltar e Natação.\n\n"
            "* Respirar na Água (Ext): Homens-lagarto dente-torpe podem respirar "
            "debaixo d'água indefinidamente.\n\n"
            "* Proficiência com Armas e Armaduras: Um homem-lagarto dente-torpe é "
            "automaticamente proficiente com armas simples e escudos."
        ),
        "combat": "",
    },
]

out = {"rulebook": "Dragon Magic", "rows": rows}
(ROOT / "traducao-pt.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)

# amostra-revisao.md — 2 amostras
s0, s1 = rows[0], rows[3]
md = f"""# Amostra de revisão — Dragon Magic

Lote local para revisão. **Não publicar.**

## {s0['name']} → {s0['name_pt']}

### Descrição

{s0['description'][:700]}…

### Traços raciais (trecho)

{s0['racial_traits'][:900]}…

---

## {s1['name']} → {s1['name_pt']}

### Descrição

{s1['description'][:700]}…

### Traços raciais (trecho)

{s1['racial_traits'][:900]}…

---

**Total traduzido:** {len(rows)} raças (status create).
"""
(ROOT / "amostra-revisao.md").write_text(md, encoding="utf-8")
print(f"OK dragon-magic: {len(rows)} rows -> {ROOT / 'traducao-pt.json'}")
