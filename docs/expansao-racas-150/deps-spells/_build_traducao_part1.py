# -*- coding: utf-8 -*-
"""Build traducao-pt-part1.json for first half of race-linked spells."""
from __future__ import annotations

import json
from pathlib import Path

DIR = Path(__file__).resolve().parent
SRC = DIR / "importar-en.json"
OUT = DIR / "traducao-pt-part1.json"

# Pre-authored PT rows keyed by pk. Only non-empty EN fields are kept when writing.
TRANSLATIONS: dict[int, dict] = {
    2525: {
        "name_pt": "Transe Animal",
        "casting_time": "1 ação padrão",
        "range": "Curto (7,5 m + 1,5 m/2 níveis)",
        "target": "Animais ou bestas mágicas com Inteligência 1 ou 2",
        "duration": "Concentração",
        "saving_throw": "Vontade anula; veja o texto",
        "spell_resistance": "Sim",
        "description": (
            "Seus movimentos ondulantes e sua música (ou canto, ou entoação) obrigam animais e bestas mágicas a não fazer nada além de observá-lo.  "
            "Somente uma criatura com pontuação de Inteligência 1 ou 2 pode ser fascinada por esta magia.  "
            "Role 2d6 para determinar o número total de DV de criaturas que você fascina.  "
            "Os alvos mais próximos são selecionados primeiro até que nenhum outro alvo dentro do alcance possa ser afetado.  "
            "Por exemplo, se Vadania afetar 7 DV de animais e houver vários lobos de 2 DV dentro do alcance curto, somente os três lobos mais próximos serão afetados.\n\n"
            "Uma besta mágica, um animal dire ou um animal treinado para atacar ou guardar tem direito a um Teste de Resistência; um animal não treinado para atacar ou guardar não tem.\n\n"
            "*Especial: Ao conjurar _transe animal_ como magia do Domínio Escamados, somente criaturas ofídias e reptilianas são afetadas.*"
        ),
    },
    2526: {
        "name_pt": "Antipatia",
        "casting_time": "1 hora",
        "range": "Curto (7,5 m + 1,5 m/2 níveis)",
        "target": "Um local (até um cubo de 3 m/nível) ou um objeto",
        "duration": "2 horas/nível (D)",
        "saving_throw": "Vontade parcial",
        "spell_resistance": "Sim",
        "description": (
            "Você faz um objeto ou local emanar vibrações mágicas que repelem um tipo específico de criatura inteligente ou criaturas de uma tendência particular, conforme definido por você.  "
            "O tipo de criatura a ser afetada deve ser nomeado especificamente — por exemplo, dragões vermelhos, gigantes das colinas, homens-rato, lammasus, cloakers ou vampiros.  "
            "Um subtipo de criatura (como goblinóide) não é específico o bastante.  "
            "Da mesma forma, a tendência específica a ser repelida deve ser nomeada — por exemplo, caótico maligno, caótico bom, leal neutro ou neutro.\n\n"
            "Criaturas do tipo ou tendência designados sentem um impulso irresistível de deixar a área ou de evitar o item afetado. Uma compulsão as força a abandonar a área ou o item, evitando-o e nunca retornando a ele de livre vontade enquanto a magia estiver em efeito.  "
            "Uma criatura que obtém sucesso em um Teste de Resistência pode permanecer na área ou tocar o item, mas se sente desconfortável ao fazê-lo.  "
            "Esse desconforto distrativo reduz a pontuação de Destreza da criatura em 4 pontos.\n\n"
            "_Antipatia_ anula e dissipa \"simpatia\":spells/players-handbook-v35--6/sympathy--2579/.\n\n"
            "_Componente Material Arcano:_ Um pedaço de alúmen embebido em vinagre."
        ),
    },
    2781: {
        "name_pt": "Polimorfia Maldosa",
        "casting_time": "1 ação padrão",
        "range": "Curto (7,5 m + 1,5 m/2 níveis)",
        "target": "Uma criatura",
        "duration": "Permanente",
        "saving_throw": "Fortitude anula, Vontade parcial; veja o texto",
        "spell_resistance": "Sim",
        "description": (
            "Você transforma o sujeito em um animal Pequeno ou menor com no máximo 1 DV (como um cão, lagarto, macaco ou sapo). "
            "O sujeito assume todas as estatísticas e habilidades especiais de um membro médio da nova forma no lugar das suas, exceto pelo seguinte:\n\n"
            "• O alvo retém sua própria tendência (e personalidade, dentro dos limites das pontuações de habilidade da nova forma).\n"
            "• Se o alvo tiver o subtipo metamorfo, ele retém esse subtipo.\n"
            "• O alvo retém seus próprios pontos de vida.\n"
            "• O alvo é tratado como tendo seus Dados de Vida normais para fins de julgar efeitos baseados em DV, como a magia sono, embora use o bônus base de ataque, os bônus base de Teste de Resistência e todas as outras estatísticas derivadas dos Dados de Vida da nova forma.\n"
            "• O alvo também retém a capacidade de compreender (mas não de falar) os idiomas que compreendia em sua forma original. Ele pode escrever nos idiomas que compreende, mas somente se a forma for capaz de escrever de alguma maneira (como desenhar na terra com uma pata).\n\n"
            "Com essas exceções, as estatísticas de jogo normais do alvo são substituídas pelas da nova forma. O alvo perde todas as habilidades especiais que possui em sua forma normal, incluindo suas características de classe.\n\n"
            "Todos os itens vestidos ou carregados pelo sujeito caem ao chão a seus pés, mesmo que pudessem ser vestidos ou carregados pela nova forma.\n\n"
            "Se a nova forma se revelar fatal para a criatura (por exemplo, se você polimorfasse um alvo terrestre em um peixe, ou um alvo aéreo em um sapo), o sujeito recebe um bônus de +4 no teste.\n\n"
            "Se o sujeito permanecer na nova forma por 24 horas consecutivas, deve tentar um Teste de Resistência de Vontade. Se este teste falhar, ele perde a capacidade de compreender linguagem, bem como todas as outras memórias de sua forma anterior, e seus Dados de Vida e pontos de vida mudam para corresponder a uma criatura média de sua nova forma. Essas habilidades e estatísticas retornam ao normal se o efeito for encerrado mais tarde.\n\n"
            "Criaturas incorpóreas ou gasosas são imunes a polimorfia maldosa, e uma criatura com o subtipo metamorfo (como um licantropo ou um doppelganger) pode reverter à sua forma natural como uma ação padrão (o que encerra o efeito da magia)."
        ),
    },
    2305: {
        "name_pt": "Banimento",
        "casting_time": "1 ação padrão",
        "range": "Curto (7,5 m + 1,5 m/2 níveis)",
        "target": "Uma ou mais criaturas extraplanares, nenhuma das quais pode estar a mais de 9 m de outra",
        "duration": "Instantânea",
        "saving_throw": "Vontade anula",
        "spell_resistance": "Sim",
        "description": (
            "Uma magia banimento é uma versão mais poderosa da magia expulsão. Ela permite forçar criaturas extraplanares a saírem do seu plano natal. "
            "Até 2 Dados de Vida de criaturas por nível de conjurador podem ser banidos. "
            "Você pode melhorar a chance de sucesso da magia apresentando ao menos um objeto ou substância que o alvo odeie, tema ou de outro modo se oponha. "
            "Para cada objeto ou substância desse tipo, você ganha um bônus de +1 em seu teste de nível de conjurador para superar a Resistência à Magia do alvo (se houver), e a CD do Teste de Resistência aumenta em 2. "
            "Por exemplo, se esta magia fosse conjurada contra um demônio que odiasse a luz e fosse vulnerável a água benta e armas de ferro frio, você poderia usar ferro, água benta e uma tocha na magia. "
            "Os três itens lhe dariam um bônus de +3 em seu teste para superar a Resistência à Magia do demônio e adicionariam 6 à CD do teste da magia.\n\n"
            "A critério do Mestre, certos itens raros podem funcionar duas vezes melhor que um item normal para fins dos bônus (cada um fornecendo um bônus de +2 no teste de nível de conjurador contra Resistência à Magia e aumentando a CD do teste em 4).\n\n"
            "Foco Arcano: Qualquer item que seja desagradável ao sujeito (opcional, veja acima)."
        ),
    },
    2715: {
        "name_pt": "Cegueira/Surdez",
        "casting_time": "1 ação padrão",
        "range": "Médio (30 m + 3 m/nível)",
        "target": "Uma criatura viva",
        "duration": "Permanente (D)",
        "saving_throw": "Fortitude anula",
        "spell_resistance": "Sim",
        "description": (
            "Você invoca os poderes da não-vida para tornar o sujeito cego ou surdo, conforme escolher."
        ),
    },
    2716: {
        "name_pt": "Causar Medo",
        "casting_time": "1 ação padrão",
        "range": "Curto (7,5 m + 1,5 m/2 níveis)",
        "target": "Uma criatura viva com 5 DV ou menos",
        "duration": "1d4 rodadas ou 1 rodada; veja o texto",
        "saving_throw": "Vontade parcial",
        "spell_resistance": "Sim",
        "description": (
            "A criatura afetada fica amedrontada. Se o sujeito obtiver sucesso em um Teste de Resistência de Vontade, fica abalado por 1 rodada. "
            "Criaturas com 6 ou mais Dados de Vida são imunes a este efeito.\n\n"
            "_Causar medo_ anula e dissipa \"_remover medo_\":spells/players-handbook-v35--6/remove-fear--2353/."
        ),
    },
    513: {
        "name_pt": "Camaleão",
        "casting_time": "1 rodada",
        "range": "Toque",
        "target": "Criatura tocada",
        "duration": "1 hora/nível",
        "saving_throw": "Nenhum",
        "spell_resistance": "Sim (inofensivo)",
        "description": (
            "Esta magia altera a coloração do corpo e das roupas do receptor de modo a misturá-lo ao fundo ao redor, concedendo à criatura um bônus de circunstância de +10 em quaisquer testes de Esconder-se.\n"
            "Em áreas onde o fundo muda gradualmente (como ao sair da floresta para um campo verde), a coloração muda com rapidez suficiente para conceder o bônus enquanto se move a até metade do deslocamento normal.\n"
            "Quando o fundo muda abruptamente (da floresta para uma parede de pedra, por exemplo), a criatura perde o\n"
            "bônus de circunstância por 1 rodada enquanto a mudança de coloração tem efeito.\n"
            "Componente Material: A pele trocada de um pequeno lagarto."
        ),
    },
    3783: {
        "name_pt": "Mudar a Si Mesmo",
        "casting_time": "1 ação",
        "range": "Pessoal",
        "target": "Você",
        "duration": "10 minutos/nível (D)",
        "description": (
            "Você faz a si mesmo — incluindo roupas, armadura, armas e equipamento — parecer diferente. Você pode parecer 30 cm mais baixo ou mais alto, magro, gordo ou intermediário. "
            "Você não pode mudar seu tipo corporal. Por exemplo, um conjurador humano poderia parecer humano, humanóide ou como qualquer outra criatura bípede de forma geralmente humana. "
            "De resto, a extensão da mudança aparente fica a seu critério. Você poderia adicionar ou ocultar um traço menor, como uma verruga ou uma barba, ou parecer uma pessoa inteiramente diferente. "
            "A magia não fornece as habilidades ou maneirismos da forma escolhida. Ela altera as propriedades táteis (toque) ou audíveis (som) percebidas de você ou de seu equipamento. "
            "Um machado de batalha feito para parecer uma adaga ainda funciona como um machado de batalha.\n\n"
            "Se você usar esta magia para criar um disfarce, recebe um bônus de +10 no teste de Disfarce.\n\n"
            "Nota: Criaturas obtêm Testes de Resistência de Vontade para reconhecer o glamour como uma ilusão se interagirem com ele (como tocá-lo e perceber que isso não corresponde ao que veem, no caso desta magia)."
        ),
    },
    2717: {
        "name_pt": "Toque Gélido",
        "casting_time": "1 ação padrão",
        "range": "Toque",
        "target": "Criatura ou criaturas tocadas (até uma/nível)",
        "duration": "Instantânea",
        "saving_throw": "Fortitude parcial ou Vontade anula; veja o texto",
        "spell_resistance": "Sim",
        "description": (
            "Um toque de sua mão, que brilha com energia azul, rompe a força vital de criaturas vivas.\n"
            "Cada toque canaliza energia negativa que causa 1d6 pontos de dano.\n"
            "A criatura tocada também sofre 1 ponto de dano de Força, a menos que obtenha sucesso em um Teste de Resistência de Fortitude.\n"
            "Você pode usar este ataque de toque corpo a corpo até uma vez por nível.\n"
            "Uma criatura morta-viva que você toque não sofre dano de nenhum dos tipos, mas deve obter sucesso em um Teste de Resistência de Vontade ou fugir como se estivesse em pânico por 1d4 rodadas +1 rodada por nível de conjurador."
        ),
    },
    2376: {
        "name_pt": "Criar Água",
        "casting_time": "1 ação padrão",
        "range": "Curto (7,5 m + 1,5 m/2 níveis)",
        "effect": "Até 8 litros de água/nível",
        "duration": "Instantânea",
        "saving_throw": "Nenhum",
        "spell_resistance": "Não",
        "description": (
            "Esta magia gera água saudável e potável, igual à água limpa da chuva.\n"
            "A água pode ser criada em uma área tão pequena quanto a que realmente contenha o líquido, ou em uma área três vezes maior —\n"
            "possivelmente criando uma tromba d'água ou enchendo muitos pequenos recipientes.\n"
            "Nota: Magias de Conjuração não podem criar substâncias ou objetos dentro de uma criatura.\n"
            "A água pesa cerca de 1 kg por litro.\n"
            "Um pé cúbico de água contém cerca de 30 litros e pesa cerca de 30 kg."
        ),
    },
    2599: {
        "name_pt": "Luzes Dançantes",
        "casting_time": "1 ação padrão",
        "range": "Médio (30 m + 3 m/nível)",
        "effect": "Até quatro luzes, todas dentro de uma área de 3 m de raio",
        "duration": "1 minuto (D)",
        "saving_throw": "Nenhum",
        "spell_resistance": "Não",
        "description": (
            "Dependendo da versão selecionada, você cria até quatro luzes que se assemelham a lanternas ou tochas (e projetam essa quantidade de luz), "
            "ou até quatro esferas brilhantes de luz (que se parecem com fogos-fátuos), ou uma forma vagamente humanóide fracamente luminosa.\n"
            "As luzes dançantes devem permanecer dentro de uma área de 3 m de raio em relação umas às outras, mas de outro modo se movem como você desejar (sem necessidade de concentração): "
            "para frente ou para trás, para cima ou para baixo, em linha reta ou virando cantos, ou coisas semelhantes.\n"
            "As luzes podem se mover até 30 m por rodada.\n"
            "Uma luz se apaga se a distância entre você e ela ultrapassar o alcance da magia.\n"
            "Luzes dançantes podem ser tornadas permanentes com uma magia permanência."
        ),
    },
    2600: {
        "name_pt": "Escuridão",
        "casting_time": "1 ação padrão",
        "range": "Toque",
        "target": "Objeto tocado",
        "duration": "10 min./nível (D)",
        "saving_throw": "Nenhum",
        "spell_resistance": "Não",
        "description": (
            "Esta magia faz um objeto irradiar iluminação sombria até um raio de 6 m.\n"
            "Todas as criaturas na área ganham camuflagem (20% de chance de erro).\n"
            "Mesmo criaturas que normalmente podem ver nessas condições (como com visão no escuro ou visão na penumbra) têm a chance de erro em uma área envolta em escuridão mágica.\n"
            "Luzes normais (tochas, velas, lanternas e assim por diante) são incapazes de clarear a área, assim como magias de luz de nível inferior (como luz ou luzes dançantes).\n"
            "Magias de luz de nível superior (como luz do dia) não são afetadas por escuridão.\n"
            "Se escuridão for conjurada em um objeto pequeno que então for colocado dentro ou sob uma cobertura à prova de luz, o efeito da magia fica bloqueado até que a cobertura seja removida.\n"
            "Escuridão anula ou dissipa qualquer magia de luz de nível de magia igual ou inferior.\n"
            "Componente Material Arcano: Um pouco de pelo de morcego e ou uma gota de piche ou um pedaço de carvão."
        ),
    },
    2602: {
        "name_pt": "Escuridão Profunda",
        "duration": "Um dia/nível (D)",
        "description": (
            "Esta magia funciona como \"_escuridão_\":spells/players-handbook-v35--6/darkness--2600/, exceto que o objeto irradia iluminação sombria em um raio de 18 m e a escuridão dura mais.\n"
            "Luz do dia trazida para uma área de escuridão profunda (ou vice-versa) é temporariamente anulada, de modo que as condições de luz que de outro modo prevaleceriam existem nas áreas de efeito sobrepostas.\n"
            "Escuridão profunda anula e dissipa qualquer magia de luz de nível igual ou inferior, incluindo luz do dia e luz."
        ),
    },
    2490: {
        "name_pt": "Detectar Veneno",
        "casting_time": "1 ação padrão",
        "range": "Curto (7,5 m + 1,5 m/2 níveis)",
        "target": "Uma criatura, um objeto ou um cubo de 1,5 m",
        "duration": "Instantânea",
        "saving_throw": "Nenhum",
        "spell_resistance": "Não",
        "description": (
            "Você determina se uma criatura, objeto ou área foi envenenada ou é venenosa.\n"
            "Você pode determinar o tipo exato de veneno com um teste de Sabedoria CD 20.\n"
            "Um personagem com a perícia Ofício (alquimia) pode tentar um teste de Ofício (alquimia) CD 20 se o teste de Sabedoria falhar, ou pode tentar o teste de Ofício (alquimia) antes do teste de Sabedoria.\n"
            "A magia pode penetrar barreiras, mas 30 cm de pedra, 2,5 cm de metal comum, uma folha fina de chumbo ou 90 cm de madeira ou terra a bloqueiam."
        ),
    },
    2666: {
        "name_pt": "Disfarçar a Si Mesmo",
        "casting_time": "1 ação padrão",
        "range": "Pessoal",
        "target": "Você",
        "duration": "10 min./nível (D)",
        "description": (
            "Você faz a si mesmo — incluindo roupas, armadura, armas e equipamento — parecer diferente. Você pode parecer 30 cm mais baixo ou mais alto, magro, gordo ou intermediário. "
            "Você não pode mudar seu tipo corporal. Por exemplo, um conjurador humano poderia parecer humano, humanóide ou como qualquer outra criatura bípede de forma humana. "
            "De resto, a extensão da mudança aparente fica a seu critério. Você poderia adicionar ou ocultar um traço menor ou parecer uma pessoa inteiramente diferente. "
            "A magia não fornece as habilidades ou maneirismos da forma escolhida, nem altera as propriedades táteis (toque) ou audíveis (som) percebidas de você ou de seu equipamento. "
            "Um machado de batalha feito para parecer uma adaga ainda funciona como um machado de batalha.\n\n"
            "Se você usar esta magia para criar um disfarce, recebe um bônus de +10 no teste de Disfarce.\n\n"
            "Uma criatura que interaja com o glamour obtém um Teste de Resistência de Vontade para reconhecê-lo como uma ilusão. "
            "Por exemplo, uma criatura que o tocasse e percebesse que a sensação tátil não correspondia à visual teria direito a tal teste."
        ),
    },
    2805: {
        "name_pt": "Aumentar Pessoa",
        "casting_time": "1 rodada",
        "range": "Curto (7,5 m + 1,5 m/2 níveis)",
        "target": "Uma criatura humanóide",
        "duration": "1 min./nível (D)",
        "saving_throw": "Fortitude anula",
        "spell_resistance": "Sim",
        "description": (
            "Esta magia causa crescimento instantâneo de uma criatura humanóide, dobrando sua altura e multiplicando seu peso por 8.\n"
            "Este aumento muda a categoria de tamanho da criatura para a próxima maior.\n"
            "O alvo ganha um bônus de tamanho de +2 em Força, uma penalidade de tamanho de -2 em Destreza (até um mínimo de 1) e uma penalidade de -1 em jogadas de ataque e CA devido ao seu tamanho aumentado.\n"
            "Uma criatura humanóide cujo tamanho aumente para Grande tem um espaço de 3 m e um alcance natural de 3 m.\n"
            "Esta magia não altera o deslocamento do alvo.\n"
            "Se não houver espaço suficiente para o crescimento desejado, a criatura atinge o tamanho máximo possível e pode fazer um teste de Força (usando sua Força aumentada) para romper quaisquer cercamentos no processo.\n"
            "Se falhar, fica constrangida sem dano pelos materiais que a envolvem — a magia não pode ser usada para esmagar uma criatura aumentando seu tamanho.\n"
            "Todo o equipamento vestido ou carregado por uma criatura é similarmente aumentado pela magia.\n"
            "Armas de combate corpo a corpo e de projétil afetadas por esta magia causam mais dano (veja a Tabela 2-2 no Livro do Mestre).\n"
            "Outras propriedades mágicas não são afetadas por esta magia.\n"
            "Qualquer item aumentado que deixe a posse de uma criatura aumentada (incluindo um projétil ou arma arremessada) instantaneamente retorna ao seu tamanho normal.\n"
            "Isso significa que armas arremessadas causam seu dano normal, e projéteis causam dano com base no tamanho da arma que os disparou.\n"
            "Propriedades mágicas de itens aumentados não são aumentadas por esta magia — uma espada +1 aumentada ainda tem apenas um bônus de melhoria de +1, uma varinha do tamanho de um cajado ainda é capaz apenas de suas funções normais, uma poção de tamanho gigante meramente exige maior ingestão de fluido para que seus efeitos mágicos operem, e assim por diante.\n"
            "Múltiplos efeitos mágicos que aumentam o tamanho não se acumulam, o que significa (entre outras coisas) que você não pode usar uma segunda conjuração desta magia para aumentar ainda mais o tamanho de um humanóide que ainda esteja sob o efeito da primeira conjuração.\n"
            "Aumentar pessoa anula e dissipa reduzir pessoa.\n"
            "Aumentar pessoa pode ser tornada permanente com uma magia permanência.\n"
            "Componente Material: Uma pitada de ferro em pó."
        ),
    },
    2807: {
        "name_pt": "Entrelaçar",
        "casting_time": "1 ação padrão",
        "range": "Longo (120 m + 12 m/nível)",
        "area": "Plantas em uma dispersão de 12 m de raio",
        "duration": "1 min./nível (D)",
        "saving_throw": "Reflexos parcial; veja o texto",
        "spell_resistance": "Não",
        "description": (
            "Gramas, ervas daninhas, arbustos e até árvores enrolam, torcem e entrelaçam criaturas na área ou que entrem na área, prendendo-as firmemente e fazendo-as ficar entrelaçadas.\n"
            "A criatura pode se libertar e se mover com metade de seu deslocamento normal usando uma ação de rodada completa para fazer um teste de Força CD 20 ou um teste de Arte da Fuga CD 20.\n"
            "Uma criatura que obtém sucesso em um Teste de Resistência de Reflexos não fica entrelaçada, mas ainda assim só pode se mover com metade do deslocamento pela área.\n"
            "A cada rodada em seu turno, as plantas tentam novamente entrelaçar todas as criaturas que evitaram ou escaparam do entrelaçamento.\n"
            "Nota: O Mestre pode alterar um pouco os efeitos da magia, com base na natureza das plantas entrelaçantes."
        ),
    },
    2609: {
        "name_pt": "Fogo-Fátuo",
        "casting_time": "1 ação padrão",
        "range": "Longo (120 m + 12 m/nível)",
        "area": "Criaturas e objetos dentro de uma explosão de 1,5 m de raio",
        "duration": "1 min./nível (D)",
        "saving_throw": "Nenhum",
        "spell_resistance": "Sim",
        "description": (
            "Um brilho pálido envolve e contorna os sujeitos.\n"
            "Sujeitos contornados emanam luz como velas.\n"
            "Criaturas contornadas não se beneficiam da camuflagem normalmente fornecida por escuridão (embora um efeito de escuridão mágica de 2º nível ou\n"
            "superior funcione normalmente), desfocamento, deslocamento, invisibilidade ou efeitos semelhantes.\n"
            "A luz é fraca demais para ter qualquer efeito especial sobre mortos-vivos ou criaturas que habitam a escuridão e são vulneráveis à luz.\n"
            "O fogo-fátuo pode ser azul, verde ou violeta, conforme sua escolha no momento da conjuração.\n"
            "O fogo-fátuo não causa nenhum dano aos objetos ou criaturas assim contornados."
        ),
    },
    2670: {
        "name_pt": "Som Fantasma",
        "casting_time": "1 ação padrão",
        "range": "Curto (7,5 m + 1,5 m/2 níveis)",
        "effect": "Sons ilusórios",
        "duration": "1 rodada/nível (D)",
        "saving_throw": "Vontade descrença (se interagir)",
        "spell_resistance": "Não",
        "description": (
            "Som fantasma permite que você crie um volume de som que sobe, recua, se aproxima ou permanece em um lugar fixo.\n"
            "Você escolhe que tipo de som som fantasma cria ao conjurá-lo e não pode depois mudar o caráter básico do som.\n"
            "O volume do som criado depende do seu nível.\n"
            "Você pode produzir tanto ruído quanto quatro humanos normais por nível de conjurador (máximo vinte humanos).\n"
            "Assim, sons de conversa, canto, grito, caminhada, marcha ou corrida podem ser criados.\n"
            "O ruído que uma magia som fantasma produz pode ser virtualmente qualquer tipo de som dentro do limite de volume.\n"
            "Uma horda de ratos correndo e guinchando tem cerca do mesmo volume que oito humanos correndo e gritando.\n"
            "Um leão rugindo equivale ao ruído de dezesseis humanos, enquanto um tigre dire rugindo equivale ao ruído de vinte humanos.\n"
            "Som fantasma pode aumentar a eficácia de uma magia imagem silenciosa.\n"
            "Som fantasma pode ser tornada permanente com uma magia permanência.\n"
            "Componente Material: Um pouco de lã ou um pequeno pedaço de cera."
        ),
    },
}


def main() -> None:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    rows = data["rows"]
    half = len(rows) // 2
    part = rows[:half]

    out_rows = []
    for r in part:
        pk = r["pk"]
        en = {k: v for k, v in r["en"].items() if v not in (None, "")}
        tr = TRANSLATIONS[pk]
        row = {"pk": pk, "name": r["name"], "name_pt": tr["name_pt"]}
        for key in (
            "casting_time",
            "range",
            "target",
            "effect",
            "area",
            "duration",
            "saving_throw",
            "spell_resistance",
            "description",
            "extra_components",
        ):
            if key in en and key in tr and tr[key] not in (None, ""):
                row[key] = tr[key]
            elif key in en and key not in tr:
                raise SystemExit(f"Missing PT for pk={pk} field={key}")
        # Ensure we didn't invent fields absent from EN
        for key in list(row):
            if key in ("pk", "name", "name_pt"):
                continue
            if key not in en:
                raise SystemExit(f"Extra PT field pk={pk} field={key}")
        out_rows.append(row)

    payload = {"part": 1, "rows": out_rows}
    OUT.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {len(out_rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
