---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c1-autoria
commit: 7ae428fe13c1c0b56a27f756658972508ad1b145
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049 (melhoria/v049-g2-c1-autoria, #1161, E1.79)

Revalidação da volta 1, instância diferente da autora. Delta lido: `forge-check parecer delta docs/reviews/v049-g2-c1-autoria.md`, intervalo `300ad7e8..7ae428fe`, no domínio `changelog.d/v049-g2-c1-autoria.md`, `hooks/conformidade.py` (+45 −6), `tests/apoio_volta_unica.py`, `tests/mutantes/v049-g2-c1-autoria{,-2,-3}.json`, `tests/provas/v0479-corpus-custo.md` e `tests/test_conformidade_pareceres.py`. Código do item somado: cerca de 55 linhas, dentro do teto H1, um comportamento (M9.2).

- ci: 7ae428fe13c1c0b56a27f756658972508ad1b145 verde (`gh pr checks 1161`: suíte 1/10 a 10/10, instalação, passos, python 3.14, verificações longas, teto de pulados, árvore já provada e catraca (conferência) em `pass`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`).
- Mutantes declarados M1 a M17 (`tests/mutantes/v049-g2-c1-autoria.json`, `-2.json`, `-3.json`): `bin/forge-mutante --processos 1` no 7ae428fe, com carga < 8: os 17 morreram. `--cobertura --base 300ad7e8`: toda guarda mudada coberta.
- Suíte inteira não rodada aqui (trabalho leve, ordem do dono 03/12).

## Achados da 1.ª rodada
- A1 (ancestral como destino): os casos S1 a S3 e os da segurança agora recusam (teste `test_autoria_jsonl_ancestral_como_destino`, M3 a M5, M15, M16). A cobertura vai só até o pai de `.forge` (a pasta com `.forge/run`); o ancestral acima dele escapa: ver A3.
- A2 (elo físico): resolvido. `elo_do_registro` confere `st_nlink` e `samefile` contra `self.h.run()/autoria.jsonl`; o `stat` que falha não vira erro interno (M17). O registro como origem de `ln`/`cp -l` recusa para todo papel (M11).
- `git clean -x`/`-X` (A3 da segurança): recusa sem pathspec, com `.forge/run`, com o arquivo e com `..` de uma subpasta; `-n` segue livre (S5 a S7).

## Achados
- A3 (bloqueante) hooks/conformidade.py:4560 · Ancestral acima da pasta com `.forge/run` escapa: `cp -r falso/<projeto> ..` e `rsync -a falso/<projeto> ..` saem rc 0 e trocam o registro (S1 a S3). Confira se `self.h.run()/autoria.jsonl` fica sob o alvo resolvido.
- A4 (recomendado) hooks/conformidade.py:4561 · `alvo/run/autoria.jsonl` sem conferir existência: toda pasta `forge` como destino de `cp -r`/`rsync` vira trava sem registro ali (S4). A conferência pelo registro real (A3) fecha os dois.

## Sondas
- S1 · `cp -r falso/<projeto> ..` (PeloTerminalNoForge, `.forge/run/autoria.jsonl` existente, `falso/<projeto>/.forge/run/`) · espera: rc 2, R-REVIEW M9.2 · obtido: rc 0, sem recusa
- S2 · `rsync -a falso/<projeto> ..` (mesma montagem) · espera: rc 2, R-REVIEW M9.2 · obtido: rc 0, sem recusa
- S3 · efeito do S1 fora do hook (pasta de rascunho, `cp -r falso/proj ..` dentro de `proj/`) · espera: registro intacto · obtido: `.forge/run/autoria.jsonl` passa de `original` a `forjado`
- S4 · `cp -r notas/x notas/forge/` (sem registro em `notas/forge/`) · espera: rc 0 · obtido: rc 2, R-REVIEW "escrita em forge/run/autoria.jsonl"
- S5 · `git clean -f -x` · espera: rc 2 · obtido: rc 2, R-REVIEW M9.2
- S6 · `cd notas && git clean -fdx ..` · espera: rc 2 · obtido: rc 2, R-REVIEW M9.2
- S7 · `git clean -fdxn` · espera: rc 0 · obtido: rc 0

## Parecer
Reprovado. A volta fecha o elo físico, o registro como origem, o `git clean -x` e os casos de ancestral sondados na 1.ª rodada, com teste e os 17 mutantes mortos; o código continua curto e depois da política. Falta o ancestral acima da pasta do projeto (A3), da mesma classe do A1: hooks/conformidade.py:4560 · `cp -r falso/<projeto> ..` troca o registro com rc 0 · conferir o registro real sob o alvo resolvido, com o caso no teste e mutante · bloqueia. O A4 não bloqueia e cai junto com a correção sugerida.
