---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-h10-regra-do-corte
commit: c6e1e310c3b4aa8fff8589f21a1f4c87c6b963a0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 (E1.1549, PR 1400, H10 regra do corte)

Escopo: E1.1544, PR-1 do H10-ENTREGA-GRANDE-EM-PARTES. Diff de `34899e71` a `c6e1e310`: `skills/trabalho-em-paralelo/ritmo-e-corte.md` (+7, subseção "Entrega grande em partes"), `tests/config.json` (+5 invariantes) e `changelog.d/v049-h10-regra-do-corte.md`. Só documentação e invariante: 0 linhas de código (H1 dentro do teto).

## Achados
- A1 (recomendado) skills/trabalho-em-paralelo/ritmo-e-corte.md:21 · `forge-check sobreposicao` é informativo e compara diffs de branches `melhoria/*`, não as linhas `arquivos:` dos briefs: não confere o corte antes do primeiro brief. Diga "confere as branches" ou cite a função do PR-2 (E1.1545) quando ela tiver chamador.

## Parecer
Aprovado. O texto faz o que o E1.1544 pede, nem mais nem menos: meta do dono (2 h, alvo 1 h), corte em 4 a 6 partes sem arquivo em comum pelo tech-lead antes do primeiro brief, base comum primeiro e desligada, uma parte por agente com portões próprios e SIEG-G6, entrada pelo `forge-fechar --lote` (até 3, o mesmo limite do `bin/forge-fechar`), e parte que precisa de arquivo de outra volta ao corte.

- Invariante protege o texto: os 5 trechos novos de `tests/config.json` (lidos como regex, como a suíte faz) casam no `ritmo-e-corte.md` do head; o título escapa os parênteses.
- Nenhum invariante saiu: comparação de `invariantes` entre `34899e71` e o head, 0 trechos sumidos, 585 antes e 590 depois; a única linha removida do diff é a vírgula do último trecho.
- Ordem dos commits como o pedido manda: teste (`0d7ed25d`) antes do texto (`2b6beae4`); o `c6e1e310` tira o `forge-fechar` da crase (sem `--ref` não é comando pronto). Mensagens em Conventional Commits, em português.
- Changelog por fragmento, sem editar o `CHANGELOG.md`. Sem regra nova afrouxada (`R-DECISAO`): é diretriz de corte, com a medida no PR-4 (E1.1546).
- Regras "ferramenta" pela saída do CI, sem refazer (PARECER-LE-O-CI): todos os checks do run 48765437634 e da catraca 48765437647 no head concluídos e verdes; `bateria (espera parecer)` pendente, esperando este parecer.
- ci: c6e1e310c3b4aa8fff8589f21a1f4c87c6b963a0 verde
