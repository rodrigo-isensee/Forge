---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-pura
commit: 21a3eab95f3487131edb67773c727d0ef32b1219
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 `conferir_publicacao` pura e dormente, ataques A1 a A7 (E1.1051, PR 1338)

- ci: 21a3eab95f3487131edb67773c727d0ef32b1219 verde

`gh pr checks 1338` no head 21a3eab9: suíte 1/10 a 10/10, passos, pareceres, python 3.14, verificações longas, instalação, teto de pulados, árvore provada, `catraca (conferência)` e `catraca (conferência verde, falta rótulo)` verdes. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono.

## O que mudou (1.ª rodada, diff `af1a0657..21a3eab9`)
`tests/catraca.py` (função nova `conferir_publicacao`, 36 linhas, sem chamador), `tests/test_catraca_autoria.py` (25 testes), três specs em `tests/mutantes/` e o fragmento do changelog. Nenhum outro arquivo de produção tocado; a função fica dormente até o PR-4.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 sem publicação espera; status de outro texto reprova | `test_a1_*` | lista de statuses vazia; sha256 diferente | passou |
| A2 outro PR, branch de outro PR, commit da base trazida, status noutro commit | `test_a2_*` | número do PR, id repetido em outro PR, `commit:` fora dos commits do PR | passou |
| A3 tipo na pasta errada; contexto de outro tipo | `test_a3_*` | contexto do tipo (CA2: dá `falta`, decisão do autor) | passou |
| A4 autor e committer não provam autoria | `test_a4_*` | entrada extra ignorada | passou |
| A5 conta dona: bot e outra conta; filtro antes do mais novo (CA1); comentário de outra conta | `test_a5_*` | conta, caixa do login | passou |
| A6 comentário editado ou sumido | `test_a6_*` | sha256 do comentário, id ausente | passou |
| A7 reprovado mais novo; `failure` com descrição aprovada; descrição reprovada com `success`; aprovado novo depois de reprovado antigo vale | `test_a7_*` | estado x veredito, ordem no tempo | passou |
| Forma fora do contrato falha fechada; `description`/`target_url` nulos | `test_publicacoes_fora_da_forma_levantam`, `test_status_da_dona_sem_descricao_ou_sem_url_reprova` | ValueError, nunca `falta` nem `vale` | passou |
| Legítimos: três tipos, riscos-aceitos, outros comentários, CRLF | `Legitimos.*` | normalização, escolha do comentário pelo id | passou |

A8 fica com o PR-2 e o PR-4 (fora deste diff). A decisão do autor a revisar (status de outro contexto dá `falta`, não `diverge`, CA2) é coerente: o filtro por contexto vem antes de escolher, e o texto da função e o teste `test_a3_status_de_outro_contexto_nao_vale` dizem o mesmo; aceita.

## Vermelho antes do verde
`bin/forge-testes --vermelho af1a0657 --modulos test_catraca_autoria`: os 25 testes saem `H=ok · B=erro · prova (API ausente)`; `contagem: prova (API ausente)=25`. Execução direta no head: `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_catraca_autoria` dá `Ran 25 tests ... OK`.

## Mutação
`bin/forge-mutante --cobertura --base af1a0657`: todas as condições mudadas (linhas 2464 a 2484) saem `coberta ... declarado`, sem linha de guarda descoberta. Rodada das três specs (`FORGE_SUITE_PROCS=1`; a primeira tentativa foi recusada pelo teto de carga, sem executar nada, e repetida com a máquina livre):
- `v049-e1819-1.json`: 8 de 8 morreram (linhas 2464, 2467, 2468, 2470, 2472, 2474 x3).
- `v049-e1819-2.json`: 8 de 8 morreram (linhas 2477 x2, 2479 x2, 2481 x3, 2484).
- `v049-e1819-3.json`: 3 de 3 morreram (linhas 2473 x2, 2476).
Total 19 de 19 mortos, nenhum sobrevivente nem equivalente; os quatro `(erro)` são testes declarados que quebram sob o mutante e passam sem ele.

## Sondagem à parte (sem achado)
- Empate de `created_at` entre um `success` e um `failure` da dona: `diverge` nas duas ordens da lista (o desempate é por id, independe da ordem de entrada).
- `dona` em caixa diferente (`DONA`) vale: o login é comparado em minúsculas.

## Pendências fora desta etapa
Nenhuma. O chamador (PR-4) e o passo do workflow (PR-2) não existem aqui; o contrato de entrada está no corpo do PR e é conferido pelos ataques de forma.
