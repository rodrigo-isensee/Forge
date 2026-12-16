---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 5cf7020267433e1fbee3195a1e901284ce1dbdf5
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 selar-repositorio, revalidação (E1.2523, PR 1558)

Delta 1d254b5a..5cf70202 (E1.2503). Os dois achados da rodada anterior estão resolvidos.

- ci: 5cf7020267433e1fbee3195a1e901284ce1dbdf5 verde

CI lido em 2026-12-16T09:56Z nos check-runs do sha: suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas), instalação, teto de pulados, as 5 mutações (lista e 4 specs) e a conferência da catraca (a de 09:20Z, success, depois do rerun com o corpo do PR corrigido) verdes. Ficam fora a catraca, a bateria (pareceres) e a bateria, que esperam parecer e rótulo.

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: Repositório trocado no cabeçalho diverge do git -C do corpo, reprova e não regrava | test_s1_outro_repositorio_no_cabecalho_reprova | cabeçalho × corpo | passou (vermelho na base) |
| Corpo com git -C sem a linha canônica reprova (grafia variante, linha removida) | test_s3_grafia_variante..., SemALinha, ShasNoRepositorioDoCodigo (2 testes ajustados) | ausência da linha | passou |
| Branch que anda leva cópia e sufixo da branch ao sha novo | test_s2_a_branch_que_anda_leva_o_corpo_junto | sha velho nunca sob o novo | passou |
| Hook agentes avisa repositório sumido | test_brief_vencido_avisa_a_pasta_do_codigo_que_sumiu | pasta ausente | passou |
| Head e --desde saem do código | test_head_e_desde_no_codigo | n/a | passou (controle, passa na base) |
| Divergência de linhas sem cópia no corpo | test_linhas_divergentes_sem_copia_no_corpo_reprovam | duplicidade | passou (controle) |

## Provas
- Testes: python3 -I -m unittest discover -s tests -p test_selo_repositorio.py: Ran 23 tests, OK.
- Vermelho antes do verde: bin/forge-testes --vermelho 1d254b5a --modulos test_selo_repositorio: saída "vermelho: base=1d254b5a0e86 head=f88c7c67dc87 módulos=test_selo_repositorio" (head = 5cf70202 mais um commit só de docs/security), rc=0, "contagem: não prova (passa na base)=17; prova (asserção)=6". Provam: s1, s2, s3, brief_vencido, review_sem_a_linha, linha_fora_do_cabecalho; os 17 que passam na base são controles do que já existia ou guardas só de função.
- Mutantes: bin/forge-mutante das 4 specs (v049-selar-repositorio.json, -2, -3, -4): SR1 a SR23 todos "morreu" (23 de 23), nenhum sobrevivente nem sem veredito. A checagem --cobertura --base 1d254b5a lista só linhas "coberta ... declarado, não provado" (11440, 11448, 12245, 12251, 12353), nenhuma condição sem mutante.
- Janela de carga: n/a (a mudança não é de velocidade nem E2E).

## Resolução dos achados anteriores
- A1: resolvido; o selo reprova "a linha Repositório: diverge do git -C da cópia no corpo" sem regravar o brief (s1 afirma o brief intacto).
- A2: resolvido; a conferência da catraca está verde no sha.
