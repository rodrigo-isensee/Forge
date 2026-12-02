---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-atualizar-tolera-correcao
commit: bbf18e450d7f9b754a7f1167152fd2232b93892a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1227, PR 1125, 1ª rodada no head bbf18e45)

Escopo lido: `git diff bac0f029..bbf18e45` (Base-sha do brief): `bin/forge-check`, `bin/forge-testes`, `tests/test_atualizar_tolera_correcao.py`, `tests/test_qa_doutor_034.py`, `tests/mutantes/v048-atualizar-tolera-correcao.json`, `changelog.d/v048-atualizar-tolera-correcao.md`. Item da etapa E14.1226 (cartão ATUALIZAR-RECUSA-BRIEF-VERSAO-MAIS-NOVA).

## Verificação
- ci: bbf18e450d7f9b754a7f1167152fd2232b93892a verde
- Fonte do CI: `gh pr checks 1125` com o head bbf18e45: suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas), instalação, teto de pulados e árvore já provada em `pass`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.
- Testes do diff, à mão: `python3 -m unittest tests.test_atualizar_tolera_correcao tests.test_qa_doutor_034` · 9 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v048-atualizar-tolera-correcao.json` · M1 a M4 morreram (linhas 11824, 11826, 11852).
- Cobertura das guardas: `bin/forge-mutante --cobertura --base bac0f029` · linhas 11824, 11826 e 11852 cobertas.
- Tamanho (H1): 12 linhas de código em `bin/forge-check` e 1 em `bin/forge-testes`, um comportamento; dentro do teto.

## Leitura (checklist)
1. Pedido: o cartão (item 22 da ordem do dono de 01/12, `docs/kanban/historico.md`) pede "aviso antes de atualizar e tolerância de uma versão de correção"; o brief do autor detalha: mesmo X.Y e Z um abaixo passa com aviso, diferença maior recusa com aviso claro, menor ou maior diferente recusa (falha fechada). O diff faz isso: o estado novo `correcao` vira aviso no stderr; a recusa ganha a frase da tolerância (o aviso antes de atualizar). Nem mais, nem menos.
2. Falha fechada: `comparar_com_o_cache_do_projeto` só devolve `correcao` com `atual[:2] == ultima[:2]` e `ultima[2] - atual[2] == 1`; Z dois abaixo, menor diferente (0.21.0, 0.21.3, 0.21.4) e maior diferente (1.20.4) caem em `atrasada` e seguem bloqueando `pr`, `entrega` e `brief gerar`. `versao_em_tupla` aceita só três números, então pré-versão ou forma estranha continua no `erro` de antes. O estado nasce só do cache do projeto; no Forge a guarda segue a de antes, e o hook `parecer` só bloqueia em `bloqueio`, então passa calado na tolerância, como o `forge-check`.
3. Arquivos fora da lista do brief, ambos necessários: `tests/test_qa_doutor_034.py` provava o atraso com Z+1, que agora é `correcao`; passar a Z+2 preserva a intenção (o cache prova o atraso, asserção `atrasada` igual). `bin/forge-testes`: o módulo novo entra no mapa `FORGE_CHECK`, sem o qual `--listar` não o roda numa mudança do `forge-check` (exigido por `test_testes_tocados`). O PR declara os dois.
4. Legibilidade: constantes nomeadas para as duas frases, o teste as repete como oráculo.
7. Testes: por subprocesso com `-I` e ambiente do apoio, nos três subcomandos que bloqueiam; os quatro casos do brief; cada guarda com mutante que morre.
9. Commits: `fix` e `test`, coerentes; título com o destaque `[afrouxa-regra: ...]` e o motivo.

## Achados
- A1 (recomendado) docs/hooks.md:21 · o parágrafo "Ferramenta defasada" diz que nos projetos o `forge-check` termina com erro sempre que o cache marca `defasado`; falta a tolerância de uma correção com aviso. O brief limitou os arquivos; vira cartão para atualizar o contrato.

## Parecer
Aprovado. A tolerância vale só para o mesmo X.Y com Z um abaixo, o resto segue recusado, e a mudança é a do item 22 da ordem do dono de 01/12. A1 é documentação, não devolve.
