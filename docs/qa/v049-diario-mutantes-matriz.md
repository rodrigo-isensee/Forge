---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-matriz
commit: 932c73c3cbd5c6fcd28becd58130f4a19303d023
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 (E1.1796, PR 1433, C2 da sonda do CI diário, head 932c73c3)

Depois de 932c73c3 só entraram commits de parecer (diff do head 94b7861a: `docs/reviews/` e `docs/security/`). A rodada anterior ficou inconclusiva pela mutação no sandbox.

- ci: 932c73c3cbd5c6fcd28becd58130f4a19303d023 verde

## Critério → teste → resultado
| Critério (E1.1769/E1.1787) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Matriz de 3 partes, 60 min, PARTE do matrix | `test_matriz_de_tres_partes_dentro_do_timeout` | 3 partes, timeout 60 | ok |
| Exit 1 com mutante vivo, sem `continue-on-error`, `fail-fast: false` | `test_exit_um_com_mutante_vivo`; `FiacaoDoCI` (passo com FALHA) | parte vermelha não cancela as outras | ok |
| União disjunta das 3 partes = fatia do dia nos 30 dias | `test_partes_disjuntas_cobrem_a_fatia_do_dia_de_30_dias` | cada dia 1..30, parte vazia, spec pendente | ok |
| PARTE fora de 1..3 sai 1 | `test_parte_ausente_ou_fora_de_1_a_3_e_recusada_com_saida_1` (None, "", 0, 4, -1, "1.0", " 1", "um") e a ausente em `FiacaoDoCI` | ausente, 0, 4, negativo | ok |

## Provas
- Vermelho antes do verde (`forge-testes --vermelho 45d1c8efaa78 --modulos test_diario_mutantes_matriz`, rc=0): `vermelho: base=45d1c8efaa78 head=94b7861a07f4`, `revertidos à base: .github/workflows/diario.yml, ...`, os 4 testes `H=ok · B=falha · prova (asserção)`, `contagem: prova (asserção)=4`.
- Rodada local: `test_diario_mutantes_matriz` 4 testes OK; `test_suite_partes.FiacaoDoCI` 20 testes OK.
- Mutação (12 mutantes, M1 a M12, um por linha de guarda mudada: matriz, timeout, PARTE, `pos % 3`, `pos += 1`, `ruim`, `exit "$ruim"`, `fail-fast`, checagem de PARTE, lista permitida, mensagem de saída): rodada fora do sandbox pelo Controlador no 932c73c3 (log `/tmp/claude-0/forge-mutantes-v049-melhoria-v049-diario-mutantes-matriz-devops-engineer.log`, `rev=932c73c3cbd5`, `rc=0`, 12 de 12 `morreu`). A recusa do `forge-mutante` no sandbox (carga fixa 1.00) não conta como reprovação; usei o log do Controlador, não rodei de novo. Conferi a lista contra o diff: toda guarda nova tem mutante.
- Pronto do Controlador (log `/tmp/claude-0/forge-pronto-v049-melhoria-v049-diario-mutantes-matriz-devops-engineer.log`): 2800 testes em 49 módulos, `OK (skipped=3)`, rc=0 (python 3.14).
- CI do 932c73c3 (check-runs do sha): suíte python 3.12 partes 1 a 10 verdes, instalação 3.14, bateria 3.14, verificações longas, passos, pareceres, teto de pulados, catraca (conferência): success.
- Janela de carga: não aplicável (sem E2E de velocidade nem de navegador; o que muda é um workflow de CI).
- Não provado aqui: o Python 3.12 do passo real no runner do diário (só o CI diário o roda; o teste extrai e executa o programa do passo com o Python local).
