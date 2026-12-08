# -*- coding: utf-8 -*-
"""Local review only — write traducao-pt-part3.json + amostra-part3.md. No git/publish."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent

rows = [
    {
        "pk": 2624,
        "name": "Silencing Strike",
        "name_pt": "Golpe Silenciador",
        "description": (
            "Você pode infundir seus ataques furtivos com a essência mágica do silêncio."
        ),
        "benefit": (
            "Você pode gastar um dos usos diários de sua habilidade similar a magia "
            "silêncio para transformar um ataque furtivo em um golpe silenciador. "
            "Você deve declarar o uso deste talento antes de fazer a jogada de ataque. "
            "Se acertar o alvo com um ataque corpo a corpo e causar dano de ataque "
            "furtivo com sucesso, um campo de silêncio sobrenatural também envolve o "
            "alvo. O efeito desse campo de silêncio é idêntico ao da magia de mesmo "
            "nome, exceto que não há teste de resistência para resistir a este efeito. "
            "O silêncio dura um número de rodadas igual ao seu nível de personagem. "
            "Você pode dispensar o campo como uma ação padrão."
        ),
    },
    {
        "pk": 2638,
        "name": "Skill Focus",
        "name_pt": "Foco em Perícia",
        "description": (
            "Escolha uma perícia, como Mover-se Silenciosamente. Você tem um talento "
            "especial com essa perícia."
        ),
        "benefit": (
            "Você recebe um bônus de +3 em todos os testes envolvendo essa perícia."
        ),
        "special": (
            "Você pode adquirir este talento várias vezes. Seus efeitos não se "
            "acumulam. Cada vez que adquirir o talento, ele se aplica a uma nova perícia."
        ),
    },
    {
        "pk": 2643,
        "name": "Skyrider",
        "name_pt": "Cavaleiro Celeste",
        "description": (
            "Você treinou e serviu com a cavalaria de hipogrifos que guarda a Grande Fenda."
        ),
        "benefit": (
            "Você recebe um bônus de +2 em testes de Adestrar Animais e Cavalgar (hipogrifo)."
        ),
    },
    {
        "pk": 2733,
        "name": "Spirited Charge",
        "name_pt": "Investida Espirituosa",
        "description": (
            "Você é treinado em realizar uma investida montada devastadora."
        ),
        "benefit": (
            "Quando montado e usando a ação de investida, você causa dano dobrado com "
            "uma arma corpo a corpo (ou dano triplo com uma lança)."
        ),
        "special": (
            "Um guerreiro pode selecionar Investida Espirituosa como um de seus "
            "talentos bônus de guerreiro (veja a página 38)."
        ),
    },
    {
        "pk": 2765,
        "name": "Stealthy",
        "name_pt": "Furtivo",
        "description": "Você é particularmente bom em passar despercebido.",
        "benefit": (
            "Você recebe um bônus de +2 em todos os testes de Esconder-se e "
            "Mover-se Silenciosamente."
        ),
    },
    {
        "pk": 2780,
        "name": "Stoneblood",
        "name_pt": "Sangue de Pedra",
        "description": (
            "Seu sangue é espesso como lava em resfriamento, tornando difícil você "
            "morrer depois de cair por ferimentos."
        ),
        "benefit": (
            "Quando estiver morrendo, você tem 50% de chance por rodada de se "
            "estabilizar e parar de sangrar até a morte."
        ),
        "normal": (
            "Um personagem normalmente tem 10% de chance de se estabilizar quando "
            "está morrendo."
        ),
    },
    {
        "pk": 2781,
        "name": "Stoneshaper",
        "name_pt": "Moldador de Pedra",
        "description": "Você tem um vínculo profundo e duradouro com a terra e a pedra.",
        "benefit": (
            "Você recebe um bônus de +2 em testes de Ofício (alvenaria) e um bônus "
            "de +2 em testes de conhecimento da pedra."
        ),
    },
    {
        "pk": 2782,
        "name": "Stonewalker Fist",
        "name_pt": "Punho do Andarilho de Pedra",
        "description": (
            "Você é treinado em um estilo de luta desarmada que se apoia na sua "
            "capacidade de atravessar minerais como se fossem ar."
        ),
        "benefit": (
            "Ao alterar a estrutura elemental de seus punhos para golpear através "
            "da armadura de uma criatura, você pode ignorar até um bônus de armadura "
            "de +4 devido a armadura ou escudo de metal ou pedra. (Isso de modo algum "
            "afeta ou danifica a armadura.) Você não pode usar esta habilidade em "
            "criaturas com o subtipo terra. Usar esta habilidade é uma ação livre."
        ),
        "special": (
            "Um personagem pode adquirir este talento no máximo duas vezes, mas os "
            "efeitos se acumulam."
        ),
    },
    {
        "pk": 2832,
        "name": "Summon Earth Elemental",
        "name_pt": "Convocar Elemental da Terra",
        "description": (
            "Como muitos gnomos profundos experientes, você desenvolveu a capacidade "
            "de convocar elementais da terra para ajudá-lo em tarefas."
        ),
        "benefit": (
            "Uma vez por dia, você pode convocar um elemental da terra. Se agir "
            "sozinho, só pode convocar um elemental da terra Pequeno. Para cada "
            "gnomo profundo adicional empregando este talento em conjunto com você, "
            "pode convocar um elemental da terra uma categoria de tamanho maior "
            "(veja a tabela na página 83 do Livro dos Monstros). Por exemplo, um "
            "grupo de quatro gnomos profundos com este talento pode convocar um "
            "elemental da terra Enorme, e um grupo de seis gnomos profundos pode "
            "convocar um elemental da terra ancião. Trabalhar juntos dessa forma "
            "gasta o uso desta habilidade no dia para todos os gnomos envolvidos. "
            "Esta é uma habilidade similar a magia e é tratada como se os "
            "personagens envolvidos estivessem conjurando uma magia convocar "
            "monstro do nível apropriado, com a exceção de que só podem convocar "
            "elementais da terra. Diferentemente da magia, você não pode usar "
            "esta habilidade para convocar múltiplos elementais de uma vez."
        ),
    },
    {
        "pk": 2855,
        "name": "Survivor",
        "name_pt": "Sobrevivente",
        "description": (
            "Seu povo prospera em lugares que outros consideram quase inhabitáveis, "
            "e você conhece muitos dos segredos da natureza selvagem."
        ),
        "benefit": (
            "Você recebe um bônus de +2 em testes de resistência de Fortitude e um "
            "bônus de +2 em testes de Sobrevivência."
        ),
        "special": (
            "Você só pode selecionar este talento como personagem de 1º nível. "
            "Você só pode ter um talento regional."
        ),
    },
    {
        "pk": 2862,
        "name": "Swarmfighting",
        "name_pt": "Combate em Enxame",
        "description": (
            "Você e aliados com este talento podem coordenar ataques corpo a corpo "
            "contra um único alvo e são hábeis em lutar lado a lado em espaços apertados."
        ),
        "benefit": (
            "Você pode ocupar o mesmo quadrado de 1,5 m em combate com qualquer outra "
            "criatura aliada de tamanho Pequeno ou menor que também possua o talento "
            "Combate em Enxame. Até quatro criaturas de tamanho Pequeno podem ocupar "
            "um quadrado de 1,5 m (criaturas uma categoria de tamanho menor contam "
            "como meia criatura). Quando você ataca uma criatura de tamanho Médio "
            "ou maior com um ataque corpo a corpo, e pelo menos um outro aliado com "
            "o talento Combate em Enxame ameaça o alvo, você recebe um bônus de moral "
            "de +1 na jogada de ataque. Este bônus aumenta em +1 para cada aliado "
            "adicional além do primeiro com o talento Combate em Enxame que ameace "
            "o mesmo alvo. O bônus de moral total concedido à sua jogada de ataque "
            "não pode exceder seu bônus de Destreza."
        ),
    },
    {
        "pk": 2948,
        "name": "Toughness",
        "name_pt": "Robustez",
        "description": "Você é mais resistente que o normal.",
        "benefit": "Você ganha +3 pontos de vida.",
        "special": (
            "Um personagem pode adquirir este talento várias vezes. Seus efeitos "
            "se acumulam."
        ),
    },
    {
        "pk": 2952,
        "name": "Track",
        "name_pt": "Rastrear",
        "description": (
            "Você pode seguir os rastros de criaturas e personagens na maioria dos "
            "tipos de terreno."
        ),
        "benefit": (
            "Encontrar rastros ou segui-los por 1 milha exige um teste bem-sucedido "
            "de Sobrevivência. Você deve fazer outro teste de Sobrevivência toda vez "
            "que os rastros se tornarem difíceis de seguir, como quando outros "
            "rastros os cruzam ou quando os rastros voltam e divergem.\n"
            "Você se move com metade do seu deslocamento normal (ou com o "
            "deslocamento normal com uma penalidade de –5 no teste, ou com até o "
            "dobro do deslocamento normal com uma penalidade de –20 no teste). A CD "
            "depende da superfície e das condições predominantes, conforme a tabela "
            "abaixo:.\n\n\n"
            "|_. Superfície |_. CD de Sobrevivência |_. \n"
            "| Solo muito macio | 5 |\n"
            "| Solo macio | 10 |\n"
            "| Solo firme | 15 |\n"
            "| Solo duro | 20 |\n\n"
            "_Solo Muito Macio:_ Qualquer superfície (neve fresca, poeira espessa, "
            "lama molhada) que retenha impressões profundas e nítidas de pegadas. \n"
            "_Solo Macio:_ Qualquer superfície macia o bastante para ceder à "
            "pressão, mas mais firme que lama molhada ou neve fresca, na qual uma "
            "criatura deixa pegadas frequentes, porém rasas. \n"
            "_Solo Firme:_ A maioria das superfícies externas normais (como gramados, "
            "campos, bosques e similares) ou superfícies internas excepcionalmente "
            "macias ou sujas (tapetes espessos e pisos muito sujos ou empoeirados). "
            "A criatura pode deixar alguns vestígios (galhos quebrados ou tufos de "
            "pelo), mas deixa apenas pegadas ocasionais ou parciais. \n"
            "_Solo Duro:_ Qualquer superfície que não retenha pegadas de forma "
            "alguma, como rocha nua ou um piso interno. A maioria dos leitos de "
            "córrego se enquadra nesta categoria, pois quaisquer pegadas deixadas "
            "são obscurecidas ou lavadas. A criatura deixa apenas vestígios (marcas "
            "de arrasto ou pedrinhas deslocadas). \n"
            "Vários modificadores podem se aplicar ao teste de Sobrevivência, "
            "conforme a tabela abaixo. Condição Modificador de CD de Sobrevivência "
            "A cada três criaturas no grupo sendo rastreado –1. \n\n"
            "|_. Condição Sobrevivência |_. Modificador de CD  |_.\n"
            "| A cada três criaturas no grupo sendo rastreado | –1  |\n"
            "|\\2. Tamanho da criatura ou criaturas sendo rastreadas ^1^: |\n"
            "|{padding-left:20px}.  Minúsculo | +8  |\n"
            "|{padding-left:20px}. Diminuto | +4  |\n"
            "|{padding-left:20px}. Miúdo | +2  |\n"
            "|{padding-left:20px}. Pequeno | +1  |\n"
            "|{padding-left:20px}. Médio | +0  |\n"
            "|{padding-left:20px}. Grande | –1  |\n"
            "|{padding-left:20px}. Enorme | –2  |\n"
            "|{padding-left:20px}. Imenso | –4  |\n"
            "|{padding-left:20px}. Colossal | –8  |\n"
            "| A cada 24 horas desde que o rastro foi feito | +1  |\n"
            "| A cada hora de chuva desde que o rastro foi feito | +1  |\n"
            "| Cobertura de neve fresca desde que o rastro foi feito | +10  |\n"
            "|\\2. Má visibilidade ^2^:   |\n"
            "|{padding-left:20px}. Noite nublada ou sem lua | +6  |\n"
            "|{padding-left:20px}. Clarão da lua | +3  |\n"
            "|{padding-left:20px}. Névoa ou precipitação | +3  |\n"
            "|{padding-left:20px}. Grupo rastreado oculta o rastro (e se move com metade do deslocamento) | +5  |\n\n"
            "^1^ Para um grupo de tamanhos mistos, aplique apenas o modificador da "
            "maior categoria de tamanho. \n"
            "^2^ Aplique apenas o maior modificador desta categoria. Se falhar em "
            "um teste de Sobrevivência, você pode tentar novamente após 1 hora "
            "(ao ar livre) ou 10 minutos (em interiores) de procura."
        ),
        "special": (
            "Um ranger automaticamente possui Rastrear como talento bônus. Ele não "
            "precisa selecioná-lo. Este talento não permite encontrar ou seguir os "
            "rastros feitos por um sujeito de uma magia passar sem rastros."
        ),
        "normal": (
            "Sem este talento, você pode usar a perícia Sobrevivência para encontrar "
            "rastros, mas só pode segui-los se a CD da tarefa for 10 ou menor. "
            "Alternativamente, você pode usar a perícia Procurar para encontrar uma "
            "pegada ou sinal similar da passagem de uma criatura usando as CDs "
            "dadas acima, mas não pode usar Procurar para seguir rastros, mesmo se "
            "alguém já os tiver encontrado."
        ),
    },
    {
        "pk": 2954,
        "name": "Trample",
        "name_pt": "Pisotear",
        "description": (
            "Você é treinado em usar sua montaria para derrubar oponentes."
        ),
        "benefit": (
            "Quando você tenta atropelar um oponente enquanto montado, seu alvo não "
            "pode escolher evitá-lo. Sua montaria pode fazer um ataque de casco "
            "contra qualquer alvo que você derrube, ganhando o bônus padrão de +4 "
            "nas jogadas de ataque contra alvos caídos (veja Atropelar, página 157)."
        ),
        "special": (
            "Um guerreiro pode selecionar Pisotear como um de seus talentos bônus "
            "de guerreiro (veja a página 38)."
        ),
    },
    {
        "pk": 3093,
        "name": "Water Adaptation",
        "name_pt": "Adaptação Aquática",
        "description": (
            "Você favorece seu genitor élfico aquático e desenvolveu a capacidade "
            "de respirar e se mover na água com facilidade."
        ),
        "benefit": (
            "Você pode respirar água e ar. Você ganha um deslocamento de natação "
            "de 6 m, o que significa que pode se mover pela água nessa velocidade "
            "sem fazer testes de Natação. Você recebe um bônus racial de +8 em "
            "qualquer teste de Natação. Você pode sempre optar por 10 em testes de "
            "Natação, mesmo se apressado ou ameaçado ao nadar. Você pode usar a "
            "ação de correr enquanto nada, desde que nade em linha reta."
        ),
    },
]

payload = {"part": 3, "rows": rows}
out_json = OUT / "traducao-pt-part3.json"
out_json.write_text(
    json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)

# amostra: Survivor + Swarmfighting (Oral History fora do slice — idx 30 / part2)
surv = next(r for r in rows if r["pk"] == 2855)
swarm = next(r for r in rows if r["pk"] == 2862)
sil = next(r for r in rows if r["pk"] == 2624)

amostra = f"""# Amostra — feats part 3 (revisão local)

Oral History (2098 / História Oral) **não** está neste lote (índice 30, part 2).
Neste slice: Survivor e Swarmfighting (rótulos alinhados ao Anão ártico).

## {surv['name']} → {surv['name_pt']}

**Descrição:** {surv['description']}

**Benefício:** {surv['benefit']}

**Especial:** {surv['special']}

## {swarm['name']} → {swarm['name_pt']}

**Descrição:** {swarm['description']}

**Benefício:** {swarm['benefit']}

## {sil['name']} → {sil['name_pt']} (primeiro do lote)

**Descrição:** {sil['description']}

**Benefício:** {sil['benefit']}
"""

(OUT / "amostra-part3.md").write_text(amostra, encoding="utf-8")
print("count", len(rows))
print("wrote", out_json.name, "and amostra-part3.md")
for r in rows:
    print(r["pk"], r["name"], "→", r["name_pt"])
