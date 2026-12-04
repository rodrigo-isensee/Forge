---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c1-autoria
commit: 6530a46247371908175a93bd736b969157794eea
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (melhoria/v049-g2-c1-autoria, #1161, E1.100)

Revalidação da volta 2, instância diferente da autora. Delta lido: `forge-check parecer delta docs/reviews/v049-g2-c1-autoria.md`, intervalo `7ae428fe..6530a462`, no domínio `changelog.d/v049-g2-c1-autoria.md`, `hooks/conformidade.py` (+12 −9), `tests/apoio_volta_unica.py`, `tests/mutantes/v049-g2-c1-autoria{,-2}.json`, `tests/provas/v0479-corpus-custo.md` e `tests/test_conformidade_pareceres.py`. Código do item somado com a volta segue dentro do teto H1, um comportamento (M9.2).

- ci: 6530a46247371908175a93bd736b969157794eea verde
- CI lido em `gh pr checks 1161`: suíte 1/10 a 10/10, instalação, passos, python 3.14, verificações longas, teto de pulados, árvore já provada e catraca (conferência) em `pass`; fora da conta, `catraca`, `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam parecer e rótulo).
- Testes do delta rodados um por vez, carga < 8: `test_autoria_jsonl_acima_da_raiz` e `test_autoria_jsonl_ancestral_como_destino`, em `PeloTerminal` e `PeloTerminalNoForge`: 4 OK.
- Mutantes mudados na volta: `bin/forge-mutante --processos 1 --ids M3,M4` e `--ids M14,M16` no 6530a462: os 4 morreram. `--cobertura --base 7ae428fe`: as guardas mudadas (2154, 2162, 3547) cobertas; M5 e M15 saem com o ramo `acima`, apagado.
- Suíte inteira não rodada aqui (trabalho leve, ordem do dono 03/12).

## Delta da volta 2
- A3 (ancestral acima da raiz): resolvido. `Guarda.registro_sob` confere se o registro real (`realpath(run())/autoria.jsonl`) fica sob o destino resolvido, em qualquer altura; `cp -r falso/<projeto> ..` e `rsync -a falso/<projeto> ..` recusam, e o efeito rodado deixa o registro intacto (S1 a S3 no teste novo; M3, com `parents[:3]`, morre). O `git clean -x` passa pela mesma conferência (S5, S6; M14).
- A4 (pasta `forge/` sem registro): resolvido. Só o registro que existe recusa; `cp -r notas/x notas/forge/` e o `rsync` para ela seguem livres (S4), e o `git clean -fdxn` também (S7). M4 (`is_file` trocado por `True`) morre nos testes do clone.
- Conferência pelo `run()` da cópia principal: a worktree que limpa a própria `.forge/` não alcança o registro e segue livre, o que está certo; o risco aceito no PR (cópia para ancestral antes do primeiro registro) é coerente com o `is_file`.
- Custo do corpus (+520 no interpretador, +1 subprocesso, abaixo de 0,5%) conferido na prova e no `MEDIDA_DO_CORPUS`: dentro da alçada do time.

## Parecer
Aprovado. A volta troca a busca de `run/autoria.jsonl` abaixo do destino pela conferência do registro real sob ele, o que fecha o A3 (ancestral em qualquer altura) e o A4 (pasta `forge/` sem registro) com um mecanismo menor que o anterior; teste novo com as sondas S1 a S7, mutantes das guardas mudadas mortos e CI do head verde.
