---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r1-adr-vigente
commit: 6e0a0f54edead3d1dc34e62e2050ba1b8d4fa995
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1190, R1 do G2: ADR 0019 vigente), volta 1

E1.263, revalidação só no delta `89e0cdf9..6e0a0f54` (volta E1.258; a rodada anterior, E1.257 sobre `7819d4ac`, fica no git). Delta lido: um commit, `docs/adr/README.md` (linha 28, índice) e `docs/adr/0019-parecer-como-status.md` (linhas 3 e 102), 3 inserções e 3 remoções, só texto. Nenhum código, hook, workflow, `tests/config.json` nem `hooks/conformidade.json` tocado.

## Gatilhos
Gatilhos: controle do Forge (estado da ADR do portão de pareceres, só texto)

## Conclusão
- **O delta não adianta ponto do G2.** O índice troca "(proposta; cada ponto vale a partir do item do corte G2.1 a G2.9; D3 do desenho com o dono)" por "(vigente desde 2026-12-04; cada ponto vale a partir do PR do corte que traz o código)" (`docs/adr/README.md:28`). Na ADR, "passa a `vigente` só depois" vira "pela proposta, passaria a `vigente` só depois ... (condição cumprida, acima)" (`docs/adr/0019-parecer-como-status.md:3` e `:102`). "Nada se libera por este texto" e "Vigente não adianta nenhum ponto" seguem nas duas linhas.
- **Não afrouxa controle.** A pendência D3 do dono, tirada do resumo do índice, segue no corpo da ADR, que é a fonte: `docs/adr/0019-parecer-como-status.md:58` (o G2.5 só entra com D3 a) resolvida e aplicada) e `:63` (só o dono aplica). Nenhum trecho de `invariantes` cita as frases trocadas; o único leitor dos arquivos em código, `tests/test_forge.py:8557`, não depende delas.
- **Achados anteriores:** nenhum na rodada E1.257; nada novo no delta.
- CI do head `6e0a0f54` (`gh pr checks 1190`): 22 jobs verdes; o único pendente é `bateria (espera parecer)`, que espera os pareceres desta volta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do delta (dois arquivos de texto, sem segredo). Varredores de segredo, de workflow e SAST ausentes do PATH: lacuna registrada, sem efeito num delta só de documentação.
