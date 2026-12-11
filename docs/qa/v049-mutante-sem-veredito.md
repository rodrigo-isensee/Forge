---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-sem-veredito
commit: 6fc8c3229619308977e9f795516253d3990b4705
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049-mutante-sem-veredito

PR 1380, etapa E1.1320, revalidação incremental. Base `e8136320c61816baf09855d97683def65c87a37d`; aprovado antes no `5af33ef4b98b4584485ccb150e6e59a8bbf013e7` (E1.1300); agora no head `6fc8c3229619308977e9f795516253d3990b4705`. Cópia de revisão própria, em `/root/.forge-contrib/wt/v049-mutante-sem-veredito-qa-engineer-2`. Sem interface: sem E2E nem acessibilidade.

Veredito: aprovado. O delta `5af33ef4..6fc8c322` é só `tests/test_forge_mutante.py`, linhas 833 a 842: o subprocesso do teste do sinal roda com `FORGE_ENTRADA=push`, para não pedir a vez ao semáforo nem medir a carga da máquina. O achado A1 da rodada anterior (prova de mutação e teste do sinal sem rodar por carga) fica fechado.

- ci: 6fc8c3229619308977e9f795516253d3990b4705 verde

## Delta lido (`forge-check parecer delta`)
Domínio: código e testes. Intervalo `5af33ef4..371b6656`, no domínio só `tests/test_forge_mutante.py`; o `371b6656` acrescenta apenas o parecer de review. Mudança: o `ambiente` do `Popen` ganha `FORGE_ENTRADA=push`, mantendo `TMPDIR` próprio. Não altera a asserção (rc do sinal, motivo na saída, `rc=` no log, cópia apagada): só tira o teste da dependência da carga.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Medida de pronto (SIGTERM e SIGHUP): sai 143 e 129, motivo na saída, log fecha com `rc=`, cópia apagada | `Execucao.test_sinal_no_segundo_plano_sai_sem_veredito_com_motivo_e_fecha_o_log` (subtestes SIGTERM e SIGHUP) | rodada parada no meio, mutante da fila cancelado | passou local no 6fc8c322 (abaixo) e no CI |

## Execução
Comando (na cópia de revisão, sem `-I` porque o pacote `tests` vem do diretório atual): `python3 -m unittest tests.test_forge_mutante.Execucao.test_sinal_no_segundo_plano_sai_sem_veredito_com_motivo_e_fecha_o_log`. Saída: `Ran 1 test in 2.629s` / `OK` (rc=0). No 5af33ef4 esse mesmo teste saía sem veredito local por carga; agora roda e passa, na mesma máquina carregada.

Mutação: a oficial no 6fc8c322, rodada pelo Controlador (`/root/.forge-contrib/mutante-1306.log`, lida por mim, não rerrodada): quatro mutantes, nas guardas `bin/forge-mutante:1434`, `:298`, `:1283` e `:1435`, todos `morreu`, nenhum sobrevivente; cabeçalho `rev=6fc8c3229619`. A morte deles prova que o teste do sinal falha sem o código.

## Provas
- G3: `gh run list` da branch: no `6fc8c322` os workflows CI, Catraca e Obsoletas concluídos com sucesso; no `371b6656` (descendente só com o parecer de review) idem. `gh pr checks 1380` no head `371b6656`: tudo verde, fora `bateria (espera parecer)`, pendente à espera deste parecer.
