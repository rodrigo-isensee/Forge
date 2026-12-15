---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selo-escrita-citada
commit: b2d73441fd954b0c2a6791410b25f073cdbd7f48
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049, PR 1536, revalidação (E1.2416)

Escopo: só o delta da volta E1.2413 (`2a068b9f..b2d73441`), lido por `forge-check parecer delta`; no domínio, só `bin/forge-check` (`citacoes_do_brief_de_volta`, :10362-10370, e a chamada movida para `avaliar_brief`, :10905-10907). A rodada anterior fica no git (fce486a6).

Gatilhos: controle do Forge (conferência de escrita do `brief selar`), afrouxamento de regra declarado (decisão do dono de 15/12 16:32, opção A).

- ci: b2d73441fd954b0c2a6791410b25f073cdbd7f48 verde

## Estado dos achados anteriores
- A1 (bloqueante, fce486a6): fechado. A linha de achado não sai mais da escrita pelo formato; só pareada com o parecer lido da ref (`achados_do_pedido`, via `sondas_conferidas`). S1 e S2 dão `escrita: barrada "docs/security/v049.md"` e rc 1, com --ref, sem --ref e com --ref inválida; teste `EscritaForjadaNaVolta.test_achado_com_marca_inventada_segue_barrado`.
- A2 (bloqueante, fce486a6): fechado. Sem --ref, `citacoes_do_brief_de_volta` devolve vazio (:10368) e a sonda citada segue conferida como escrita: S3 sem --ref dá barrada e rc 1. Com --ref, a sonda sai da escrita pelo formato, mas a `conferir_volta` recusa a sem par (`volta: sonda S9 de review não está nos pareceres lidos`, rc 1); com --ref que não é commit, `volta: --ref ... não é um commit`, rc 1. O selo não sela com reprova (`bin/forge-check:12326`). Testes `test_sonda_inventada_sem_ref_segue_barrada` e `test_sonda_inventada_com_ref_e_recusada_pela_volta`.

## Variantes rodadas (teste local fora do repositório, sobre `tests/test_volta_por_delta.py`, no head)
Todas rc 1 (sem selo) nas três refs (a da branch, nenhuma, inexistente): achado com id real e texto forjado; achado com a decisão do recomendado (` · entra em <caminho>`); achado com o separador ` · entra nesta volta`; sonda com id real e entrada trocada; sonda de tipo sem parecer (`revisao-devops`); caminho no `espera:` da sonda (segue conferido). O conjunto de linhas que a citação tira da escrita (`secoes_por`) e o que a volta confere (`blocos_literais`) partem do mesmo cabeçalho e do mesmo `splitlines`: nenhuma linha de sonda sai da escrita sem passar pela recusa da volta.

Nada novo aberto no delta. Riscos aceitos: nenhum. Ferramentas: só leitura e o teste local das sondas; sem varredura externa.
