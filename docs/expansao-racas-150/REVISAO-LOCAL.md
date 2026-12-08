# Revisão local — 150 raças (new → Quest)

Nada foi publicado em produção nem no git. Revise as faixas abaixo; só depois autorizar apply.

## Saneamento EN já aplicado

- footers Facebook/copyright removidos
- `source_reference` limpo (`Livro, p. N.`)
- Level Adjustment parseado dos traços quando o campo vinha 0
- restos de `span` limpos (ex.: bariaur)
- métrico Devir no PT (5 ft = 1,5 m; 30 ft = 9 m)
- links de talentos → URLs canônicas Quest

## Dependências linkadas (local pronto)

| Tipo | Traduzidos | Artefato |
|---|---:|---|
| Talentos | 49 | `deps-feats/traducao-pt.json` |
| Magias | 38 | `deps-spells/traducao-pt.json` |

Pendência: magia EN ausente pk `5027`. Nada em produção/git.

## Como revisar

1. `preview-local.html` ou `faixas/<slug>/amostra-revisao.md`
2. Raças: `importar-en.json` + `traducao-pt.json`
3. Deps: `deps-feats/` e `deps-spells/`
4. Só depois: `python publicar_racas.py apply <slug> --i-reviewed-locally`

## Faixas

| Livro | Slug | Total | Create | Traduzir | Already | EN | PT | Amostra |
|---|---|---:|---:|---:|---:|---|---|---|
| Races of Faerun | `races-of-faerun` | 35 | 35 | 0 | 0 | sim | sim (35) | sim |
| Forgotten Realms Campaign Setting | `forgotten-realms-campaign-setting` | 23 | 22 | 1 | 0 | sim | sim (23) | sim |
| Dragon Magic | `dragon-magic` | 12 | 12 | 0 | 0 | sim | sim (12) | sim |
| Races of Destiny | `races-of-destiny` | 10 | 3 | 7 | 0 | sim | sim (10) | sim |
| Stormwrack | `stormwrack` | 8 | 8 | 0 | 0 | sim | sim (8) | sim |
| Oriental Adventures | `oriental-adventures` | 7 | 0 | 7 | 0 | sim | sim (7) | sim |
| Player's Handbook v.3.5 | `player-s-handbook-v-3-5` | 7 | 0 | 6 | 1 | sim | sim (6) | sim |
| Monster Manual v.3.5 | `monster-manual-v-3-5` | 6 | 3 | 2 | 1 | sim | sim (5) | sim |
| Races of Stone | `races-of-stone` | 6 | 3 | 3 | 0 | sim | sim (6) | sim |
| Dragon Compendium | `dragon-compendium` | 5 | 0 | 5 | 0 | sim | sim (5) | sim |
| Races of the Wild | `races-of-the-wild` | 5 | 4 | 1 | 0 | sim | sim (5) | sim |
| Sandstorm | `sandstorm` | 5 | 5 | 0 | 0 | sim | sim (5) | sim |
| Monster Manual | `monster-manual` | 3 | 3 | 0 | 0 | sim | sim (3) | sim |
| Races of the Dragon | `races-of-the-dragon` | 3 | 3 | 0 | 0 | sim | sim (3) | sim |
| Serpent Kingdoms | `serpent-kingdoms` | 3 | 3 | 0 | 0 | sim | sim (3) | sim |
| Book of Vile Darkness | `book-of-vile-darkness` | 2 | 0 | 2 | 0 | sim | sim (2) | sim |
| Monster Manual III | `monster-manual-iii` | 2 | 2 | 0 | 0 | sim | sim (2) | sim |
| Savage Species | `savage-species` | 2 | 1 | 1 | 0 | sim | sim (2) | sim |
| Book of Exalted Deeds | `book-of-exalted-deeds` | 1 | 0 | 1 | 0 | sim | sim (1) | sim |
| Drow of the Underdark | `drow-of-the-underdark` | 1 | 1 | 0 | 0 | sim | sim (1) | sim |
| Eberron Campaign Setting | `eberron-campaign-setting` | 1 | 1 | 0 | 0 | sim | sim (1) | sim |
| Magic of Incarnum | `magic-of-incarnum` | 1 | 0 | 1 | 0 | sim | sim (1) | sim |
| Races of Eberron | `races-of-eberron` | 1 | 0 | 1 | 0 | sim | sim (1) | sim |
| Underdark | `underdark` | 1 | 0 | 1 | 0 | sim | sim (1) | sim |

## Amostras EN rápidas (após saneamento)

### Aquatic Elf (EN)

- source: `Races of Faerun, p. 28.`
- LA: 1

```textile
Aquatic elves have all the "elven":/races/elf-2 racial traits listed in the Player’s Handbook, except as follows:

* +2 Dexterity, —2 Intelligence. This replaces the standard bonuses and penalties most elves receive. Aquatic elves are as fleet of foot and coordinated as their land-based kin, and while they are more sturdily built than most of the other elven subraces, they have little use for study.

* Proficient with trident, longspear, and net. This replaces the standard elven proficiency with longsword, rapier, and bow.

* Swim speed 40 feet. An aquatic elf gains a +8 racial bonus on all Swim checks and can always choose to take 10 with Swim checks, even if rushed or threatened. Aquatic elves can use the run action while swimming, as long as they swim in a straight line.

* Improved Low-Light Vision (Ex): An aquatic elf can see four times as far as a human in starlight, moonlight, torchlight, and similar conditions of poor illumination. They retain the ability to distinguish color and detail under these conditions.

* Gills (Ex): Aquatic elves breathe salt water with ease. They can also breathe fresh water, but most find the experience to be very uncomfortable and are treated as
```

