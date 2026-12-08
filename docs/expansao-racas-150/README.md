# Expansão das 150 raças (new → Quest)

Artefatos locais e scripts usados para preencher a lacuna de raças do new.dndtools.org no Quest, com PT-BR, deps linkadas (talentos/magias), métrica Devir e publicação via `production_transport`.

## Produção (2026-12-08)

- Raças: **160** EN / **160** PT-BR
- Talentos linkados traduzidos: **49**
- Magias linkadas traduzidas: **39** (inclui Teleporte Maior)
- NewsEntry **#30**
- `Teleport without Error` (new pk 5027) remapeado para `Teleport, Greater` (3.5) — criação em rulebook 3.0 bloqueada pela política editorial

## Como republicar / auditar

```bash
python publicar_racas.py verify
python publicar_deps.py both
```

Apply de raças exige `--i-reviewed-locally`.
