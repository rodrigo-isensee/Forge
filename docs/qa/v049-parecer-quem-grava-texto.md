---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-quem-grava-texto
commit: e5f4a67868c80ad1fc5ed4c017c374221537c743
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (PR 1539, quem grava e envia o parecer, revalidação E1.2425)

Volta única E1.2420, só o delta de `add4c2d6` a `e5f4a678` (`forge-check parecer delta`): `agents/qa-engineer.md`, `agents/security-engineer.md`, o teste e a spec de mutantes. Rodada anterior reprovada por A1 e A2 (E1.2418).

- ci: e5f4a67868c80ad1fc5ed4c017c374221537c743 verde

`gh pr checks 1539` no head: tudo concluído e verde (suíte 1 a 10 de 10, instalação, teto de pulados, mutação), fora `bateria (espera parecer)`, que espera este parecer.

## Estado dos achados anteriores
- A1 (contrato da API) resolvido: `agents/qa-engineer.md:14` volta a "contrato da API não coberto". Preso pelo teste (marca `3. Automatize:`) e pelo mutante M3.
- A2 (marco do delta) resolvido: `agents/security-engineer.md:18` volta a "(o diff do seu domínio desde o parecer)". Preso pelo teste e pelo mutante M4.
- A4 resolvido em sentido: `agents/qa-engineer.md:26` diz "reporta, indica o dono"; o relatório de bug já traz "responsável sugerido". Preso pelo teste e por M5.
- A3 e A5 (recomendados) seguem abertos, não bloqueiam.

## Nova perda de sentido no delta
Nenhuma. Os três trechos do diff do texto, conferidos linha a linha: "não coberto" voltou; "desde o parecer" voltou; "reporta, indica o dono" mantém o mandato. A única supressão nova, "com a delegação" na linha "Brief e delegação divergem", é redundante com o título da própria linha. O teste de `REGRA` foi ajustado ao texto novo e segue exigindo 1 ocorrência por arquivo.

## Execução
- `python3 -m unittest tests.test_parecer_quem_grava_texto tests.test_achado_teto_doc tests.test_jarvis_nucleo tests.test_textos_ci_custo tests.test_modelos_citados tests.test_forge_mutante.TextoQueMandaUsarAFerramenta`: 76 testes, OK. As invariantes do `qa-engineer` em `tests/config.json` seguem casando (`test_achado_teto_doc` verde).
- Vermelho antes do verde, base no head reprovado, `bin/forge-testes --vermelho add4c2d636a517c1e8e16fb4fec17cdef3683dca --modulos test_parecer_quem_grava_texto`, rc=0:
  `vermelho: base=add4c2d636a5 head=e5f4a67868c8 módulos=test_parecer_quem_grava_texto (restrito por --modulos)`
  `...EncurtarSemMudarOSentido.test_a_linha_da_instrucao_traz_o_limite_que_ela_tinha · H=ok · B=falha · prova (asserção)`
  `...QuemGravaOParecer.test_os_dois_portoes_trazem_a_regra_numa_linha_so · H=ok · B=falha · prova (asserção)`
  `...QuemGravaOParecer.test_a_regra_vem_junto_do_envio_do_parecer · H=ok · B=ok · não prova (passa na base)` (já provado na rodada anterior contra `8027294d`)
  `contagem: não prova (passa na base)=1; prova (asserção)=2`
- Mutação: carga alta, vale o job do CI do head, run 49657713415, `mutação (specs do diff) (tests/mutantes/v049-parecer-quem-grava-texto.json)`: pass. Saída do log: `base=3a2ac9807f41… mb=3a2ac9807f41…`; M1 morreu (qa-engineer.md:20), M2 morreu (security-engineer.md:17), M3 morreu (qa-engineer.md:14), M4 morreu (security-engineer.md:18), M5 morreu (qa-engineer.md:26). Os cinco mutantes da spec morreram; M3 a M5 cobrem uma linha cada do delta.
- Janela de carga: `cpu.pressure` não existe no cgroup; `cpu.stat` lido, rodada de segundos, sem E2E nem navegador.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 de volta: QA automatiza só o contrato não coberto | `test_a_linha_da_instrucao_traz_o_limite_que_ela_tinha` + M3 | trecho "não coberto" na linha 3 | passou, vermelho em `add4c2d6`, mutante morto |
| A2 de volta: segurança lê o delta desde o parecer | idem + M4 | trecho "desde o parecer" na linha do delta | passou, vermelho em `add4c2d6`, mutante morto |
| A4: QA reporta e indica o dono | idem + M5 | trecho "indica o dono" | passou, mutante morto |
| Regra `Parecer:` do brief em uma linha por portão | `test_os_dois_portoes_trazem_a_regra_numa_linha_so` | 1 ocorrência por arquivo | passou, vermelho na base |
| Sem nova perda de sentido | conferência frase a frase do delta | `n/a` | passou |

## Achados
- A3 (recomendado) agents/security-engineer.md:20 · "testá-los" pode ser lido como só rodar os casos de abuso; o QA os escreve como teste. Não bloqueia; vira cartão depois do merge.
- A5 (recomendado) agents/qa-engineer.md:3 · a descrição perdeu "a partir da especificação" e "planejar e escrever", texto que o Jarvis lê para delegar. Não bloqueia; vira cartão depois do merge.

## Parecer
Aprovado no delta da volta: A1 e A2 voltaram e estão presos por teste que cai antes e por mutante morto no CI; M3 a M5 cobrem as três linhas mudadas; nenhuma nova perda de sentido. Sem bug aberto crítico, alto, médio ou baixo.
