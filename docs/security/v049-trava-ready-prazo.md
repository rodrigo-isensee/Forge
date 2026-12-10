---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-trava-ready-prazo
commit: 48f0457635350e050282fb44f2cfbc8b21bfbf6d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (TRAVA-PR-READY-PRAZO-3S; E1.1176, PR 1362)

- ci: 48f0457635350e050282fb44f2cfbc8b21bfbf6d verde

## Gatilhos
Gatilhos: controle do Forge (hook `parecer`, trava R-REVIEW do `gh pr ready`), classe C.

## Escopo lido
Diff `572c8ee3..48f04576`: `hooks/parecer.py` (`COMANDOS_DO_PRAZO_LONGO` em `hooks/parecer.py:52`, guarda do `MERGE_DE_PR.search` em `hooks/parecer.py:68`), `hooks/_comum.py` (comentário), `tests/test_trava_ready_prazo.py`, `tests/apoio_volta_unica.py`, `tests/provas/v0479-corpus-custo.md`, `bin/forge-testes`, `tests/mutantes/v049-trava-ready-prazo.json`, `tests/mutantes/v0456-e4a.json` e `changelog.d/v049-trava-ready-prazo.md`; o corpo do PR 1362.

## Verificações
- **Nada recusado por conteúdo passa.** O diff só muda o casamento do `prazo_longo`; `pronto_de_pr` e `verificar` (com `ATALHO`) ficam iguais. O `estender_prazo` (`hooks/_comum.py:3041`) só troca o prazo por `PRAZO_DO_MERGE_S` e nunca encurta nem libera. Ataques 2 (reprovado gravado; sem resultado e sem parecer) e 4 (aprovado de outro head ou de outro escritor) de `tests/test_trava_ready_prazo.py` rodam o `verificar` de verdade e recusam com `R-REVIEW`; rodei o arquivo aqui: 5 testes, OK.
- **Prazo vencido segue recusando.** Ataque 3: decisão em 7,5 s e 8,5 s recusa (`o hook não decidiu em 7.5 s`), pelo `prazo_vencido` (`hooks/_comum.py:3007`), que não mudou. O teto 7,5 + 2 x 0,5 s (`PRAZO_DA_SESSAO_S`) segue abaixo do `timeout` de 10 s do hook (`hooks/hooks.json`), o mesmo orçamento já medido para o merge: o corte do Claude Code, que libera, não é alcançado.
- **Quem ganha o prazo longo.** Sondas locais do `MERGE_DE_PR.search` na cópia do head: `gh pr ready x`, `/usr/bin/gh pr ready --undo x`, `x=$(gh pr ready z)` e `echo gh pr ready` ganham 7,5 s; `gh -R a/b pr ready x`, `gh pr create --title ready` e o corpo de heredoc ficam com 3 s. Ganhar prazo nunca libera (a decisão é a mesma), e o `echo` com as palavras já valia para o merge; na dúvida de leitura, o prazo comum (fecha mais cedo). Sem caminho de ataque: o agente que força o prazo longo só espera mais pela mesma recusa.
- **Mutantes e prova de custo.** M1 e M2 (`tests/mutantes/v049-trava-ready-prazo.json`) guardam a linha e o conjunto; E4A-3 e E4A-5 realinhados ao texto novo (AR-12 conferido). A medida do corpus (+812 passos, +0,317% sobre a base, na alçada de +0,5%) tem prova em `tests/provas/v0479-corpus-custo.md`.
- **CI do head.** Check-runs do commit `48f04576` concluídos e verdes (suíte 1/10 a 10/10, bateria, instalação, catraca, teto de pulados); os pulados são os de push na develop.
- **PA-7.** AR-5 (sem `python` em caminho que decide no diff), AR-7, AR-8, AR-10 e AR-11 (o diff não toca leitura de pasta, `cd`, isenção nem `gh api`), AR-12 (realinhado): nada se aplica ou ficou pendente.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e sondas locais do casamento do prazo; varreduras de segredo e de dependências não se aplicam (o diff não traz segredo, dependência nem workflow).
