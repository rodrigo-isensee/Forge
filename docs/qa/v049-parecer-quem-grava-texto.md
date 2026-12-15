---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-quem-grava-texto
commit: add4c2d636a517c1e8e16fb4fec17cdef3683dca
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (PR 1539, corte C15, quem grava e envia o parecer, E1.2418)

Base `8027294d5ac2`, diff de `6426b3fc` e `add4c2d6` (agentes `qa-engineer` e `security-engineer`, teste, spec de mutantes, fragmento). Texto de agente não tem comportamento a executar: a prova é o teste que lê o texto, mais a conferência frase a frase do encurtamento contra a base.

- ci: add4c2d636a517c1e8e16fb4fec17cdef3683dca verde

CI do `Revisar-sha` (run 49651889121, linhas citadas conferidas no head): concluído e verde; só pulados os jobs de push na develop. O run do head de parecer (`4490a86d`) ainda estava na fila ao fechar este parecer.

## Achados
- A1 (bloqueante) agents/qa-engineer.md:14 · confirmado o do review: "contrato da API não coberto" virou "contrato da API"; o QA passa a automatizar todo o contrato, não só a lacuna. Muda o que o agente faz num PR que diz só encurtar. Voltar "não coberto".
- A2 (bloqueante) agents/security-engineer.md:18 · "o diff do seu domínio desde o parecer" virou "o diff do seu domínio": perdeu o marco do delta (o que mudou depois do parecer anterior), a razão de ser da volta por delta. Voltar "desde o parecer".
- A3 (recomendado) agents/security-engineer.md:20 · "para o `qa-engineer` escrevê-los como teste" virou "testá-los": o QA escreve os testes de abuso; "testá-los" pode ser lido como só rodá-los. Voltar "escrevê-los como teste".
- A4 (recomendado) agents/qa-engineer.md:26 · confirmo A2 do review: "reporta e indica quem corrige" virou "reporta ao dono"; o relatório de bug traz "responsável sugerido".
- A5 (recomendado) agents/qa-engineer.md:3 · confirmo A3 do review: a descrição perdeu "a partir da especificação" e "planejar e escrever", texto que o Jarvis lê para delegar.

## Perdas de sentido no texto encurtado
- `qa-engineer`: "contrato da API não coberto" (A1); "reporta e indica quem corrige" (A4); descrição (A5). Sem perda: "pela skill `qa-testing`" (o frontmatter `skills: qa-testing` carrega); "uma vez" em "Passada única" (a palavra "única" fica); "Cada defeito" para "Defeito"; "para a suíte passar" para "para passar".
- `security-engineer`: A2 e A3. Sem perda: "Você revisa o pipeline e a infra pelo lado da segurança" (já está no item 2); "Achado de estilo" e "Melhoria de fábrica vista".
- Nenhuma dessas frases está fixada por teste, o que explica terem passado: nem `tests/config.json` nem os testes de texto as seguram.

## Frases fixadas e invariantes
Conferi as 9 `invariantes` de `agents/qa-engineer.md` em `tests/config.json` por regex contra o texto do head: as 9 casam. As de `invariantes_regra` (`suíte inteira roda só no CI`, oráculo na 1ª rodada, `a 1.ª rodada testa o diff da entrega...`) seguem. Nenhuma frase fixada se perdeu.

## Execução (só os testes afetados)
- `python3 -m unittest tests.test_parecer_quem_grava_texto tests.test_achado_teto_doc tests.test_jarvis_nucleo tests.test_textos_ci_custo tests.test_modelos_citados`: 72 testes, OK.
- `python3 -m unittest tests.test_forge_mutante.TextoQueMandaUsarAFerramenta` (lê `agents/qa-engineer.md`): 3 testes, OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho 8027294d5ac2a614e3450172b8b9130161b28ffa --modulos test_parecer_quem_grava_texto`, rc=0:
  `vermelho: base=8027294d5ac2 head=4490a86d81b2 módulos=test_parecer_quem_grava_texto (restrito por --modulos)`
  `...test_a_regra_vem_junto_do_envio_do_parecer · H=ok · B=falha · prova (asserção)`
  `...test_os_dois_portoes_trazem_a_regra_numa_linha_so · H=ok · B=falha · prova (asserção)`
  `contagem: prova (asserção)=2`
- Mutação (M1, M2): `bin/forge-mutante` local recusou (máquina acima do teto: load1/nproc 1.00 no teto 0.75; nada executado). Vale o job do CI do `Revisar-sha`, `mutação (specs do diff) (tests/mutantes/v049-parecer-quem-grava-texto.json)`: pass. M1 e M2 têm `de` único por arquivo.
- Janela de carga: `cpu.pressure` não existe no cgroup; `cpu.stat` lido, rodada de segundos, sem teste de navegador nem E2E; nada que a carga invalide.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os dois portões trazem a regra `Parecer:` do brief numa linha só | `test_os_dois_portoes_trazem_a_regra_numa_linha_so` | exatamente 1 ocorrência por arquivo | passou, vermelho na base |
| A regra fica logo abaixo do envio do parecer | `test_a_regra_vem_junto_do_envio_do_parecer` | posição (linha anterior) | passou, vermelho na base |
| Texto encurtado não muda o que o agente diz | nenhum teste; conferência manual | `n/a` | falhou: A1 e A2 |
| Invariantes do `qa-engineer` mantidas | `tests/config.json` (9 padrões) e `test_achado_teto_doc` | frases de regra | passou |

## Parecer
Reprovado por A1 e A2: o encurtamento mudou duas instruções (alcance da automação de contrato; marco do delta do parecer de segurança). A linha nova está certa nos dois agentes, os testes novos provam e nenhuma frase fixada se perdeu. A3 a A5 não bloqueiam. Ao voltar, o autor deve fixar por teste ao menos "não coberto" e "desde o parecer", para a perda não voltar sem barulho.
