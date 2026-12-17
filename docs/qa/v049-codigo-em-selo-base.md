---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-codigo-em-selo-base
commit: 74816ccee4d9805659831ecfe3d8f0dfd2b8b211
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-17
---
# QA: v049-codigo-em-selo-base (E1.2651, PR 1574)

- ci: 74816ccee4d9805659831ecfe3d8f0dfd2b8b211 verde

`gh pr checks 1574` no head: verde em suíte 1 a 10, passos, pareceres, verificações longas, python 3.14, instalação, teto de pulados e nas 5 specs de mutação do diff; `catraca` e `bateria` à parte esperam o parecer e o rótulo (a rodada de conferência mais nova da catraca está verde, falta o rótulo).

afrouxamento real: não

Motivo: o critério do dono (sha só no repositório do código sela; sha inexistente nos dois segue recusado; nada aceita sha sem conferir que existe) é o que o código faz. A conferência de existência não saiu, mudou de repositório: na linha canônica da cópia do parecer o sha tem de existir no repositório do código e ser ancestral do Base-sha ou de `refs/heads/<branch>` dele; sem ancestral, ou sem as duas pontas, reprova (A2, A3, CE9 a CE13 mortos). Só essa linha muda (A7: o mesmo sha em outra linha segue na regra velha), e só com `--codigo-em` válido, o `Repositório de código:` do pedido igual ao do cabeçalho (A4) e sem link para o controle (A6). O conjunto de briefs aceitos cresce em exatamente um caso, o que a issue 1524 pedia (antes recusado por falso positivo, pois o repositório consultado era o errado). Nenhum caso sem conferência de existência passa a ser aceito.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sha só no código sela (issue 1524) | `CodigoEmCitacao.test_sha_so_no_codigo_sela` (A1) | existe só no código | passou; vermelho na base |
| Sha inexistente nos dois recusa | `test_sha_inexistente_nos_dois_reprova` (A2) | inexistente | passou; vermelho na base |
| Existir no código não basta (ancestral da base/branch) | `test_sha_de_branch_solta_do_codigo_reprova`, `test_sha_de_terceiro_repositorio_reprova` (A3) | branch solta, terceiro repo | passou; vermelho na base |
| Repositório do pedido = do cabeçalho | `test_repositorio_do_pedido_igual_sela`, `..._diferente_do_pedido_reprova`, `test_pedido_ilegivel_reprova`, `test_sem_a_linha_no_brief_vale_a_raiz_mesmo_com_o_pedido` (A4) | divergência, ilegível, ausente | passou |
| Caminho inválido não dispensa | `test_caminho_invalido_nao_dispensa_o_sha` (A5) | caminho inválido | passou |
| Link e troca após validação | `test_link_para_o_controle_reprova`, `test_link_trocado_depois_da_validacao_...` (A6) | TOCTOU de link | passou |
| Só a linha canônica | `test_sha_do_codigo_fora_da_linha_da_copia_reprova`, `test_o_mesmo_sha_reprova_uma_vez` (A7) | outra linha, duplicata | passou |
| Só leitura no repo de outro dono | `test_fsmonitor_do_codigo_nao_executa` (A8) | config hostil | passou |
| Base no remoto do código (issue 1529) | `CodigoEmBaseNoRemoto` B1 a B6 (7 testes) | sem base local, tag homônima, base editada, origin do controle, ref atrasada, link | passou |

## Execução
- `python3 -m unittest tests.test_selo_repositorio`: 70 testes, OK (62,7 s).
- Vermelho antes do verde: `bin/forge-testes --vermelho 4f3c48d65e --modulos test_selo_repositorio` rc=0; `vermelho: base=4f3c48d65e51 head=74816ccee4d9 módulos=test_selo_repositorio`; contagem: não prova (passa na base)=55; prova (API ausente)=3; prova (asserção)=12. Os que passam na base são guardas de recusa que já reprovavam (A3, A5 a A7, B2 etc.) e não afrouxam: valem pela mutação abaixo.
- Mutantes: `bin/forge-mutante` nas 3 specs `v049-codigo-em-selo-base{,-2,-3}.json` (`rev=74816ccee4d9`): CE1 a CE23, todos `morreu`, nenhum sobrevivente. `--cobertura --base 4f3c48d65e`: toda condição mudada (10799, 10800, 10805, 10806, 10809, 10811, 11580 a 11600, 12006, 12013, 12082, 12083) coberta; sem linha de guarda sem mutante.
- Janela de carga (cgroup, `cpu.stat`): início usage_usec 25161679575, nr_throttled 28496 (throttled_usec 3104869700); fim usage_usec 25438305342, nr_throttled 28496. Sem throttling novo na rodada; os resultados não dependem de tempo.
- Uma rodada de mutantes foi recusada antes pelo teto de carga da máquina (load1/nproc acima de 0,75) sem executar nada; a seguinte rodou inteira.
- E2E e acessibilidade: não se aplicam (CLI da fábrica, sem tela).

## Provas
- PQ-1: `git ls-remote origin refs/heads/melhoria/v049-codigo-em-selo-base` = `74816ccee4d9805659831ecfe3d8f0dfd2b8b211`, igual ao Revisar-sha.
- PQ-2: ver `- ci:` acima.
