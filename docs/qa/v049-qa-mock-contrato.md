---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-qa-mock-contrato
commit: 94e93932c575987dd6dfffc87ade7896e5f404ae
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 qa-mock-contrato (E1.947)

- ci: 94e93932c575987dd6dfffc87ade7896e5f404ae verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Critério de pronto exige mock do consumidor e E2E de aceite no mesmo item com contrato mudado | `test_contrato_mudado_exige_mock_e_e2e_no_mesmo_item` | seção certa (`CortePelaSecao`) | passou |
| O critério anterior não afrouxa | `test_frase_anterior_segue` | palavras-chave mantidas | passou |
| Linha antiga quebrada sem mudar o sentido; teto de colunas não sobe | `test_linhas_ate_100_colunas`, `test_metricas_texto` | 100 colunas | passou |
| Regra nova do mapa não tira módulo da regra de grupo | leitura do diff do `MAPA` + `test_testes_tocados` | primeira regra que casa vence | passou |

## Cenários e resultado real
- Frase antiga (base): "Todos os cenários de prioridade alta passando, nenhum bug crítico ou alto aberto e a acessibilidade aprovada." Agora a mesma frase, só quebrada após "aberto": sentido idêntico, as três condições seguem.
- Critério novo é soma (frase nova), nada removido: não afrouxa.
- Mapa: `MAPA` é primeira-regra-vence; a nova traz `CONTEUDO + ("test_comando_pronto", "test_qa_mock_contrato")`, superconjunto do que a regra de grupo dava (`CONTEUDO + ("test_comando_pronto",)`). Nenhum módulo sai.
- Vermelho antes do verde: a seção da base (sem a frase nova) falha nas quatro palavras exigidas (`contrato`, `mock`, `e2e`, `mesmo item`) e em "não está pronto" (função `secao` do teste sobre o `SKILL.md` da base).
- Sem guarda nova nem mutante: confirmado no diff (só texto, uma regra do mapa e teste de texto).
- Locais, um por vez, `FORGE_SUITE_PROCS=1`: `tests.test_qa_mock_contrato` 8 OK; `tests.test_comando_pronto` 3 OK; `tests.test_testes_tocados` 219 OK (1 pulado, preexistente); `tests.test_metricas_texto` 2 OK.

## Revalidação no head 94e93932 (delta)
- O que mudou desde 6e4c74c7: a develop entrou por merge e o conflito do `MAPA` de `bin/forge-testes` foi resolvido mantendo as duas linhas. A regra de `skills/qa-testing/SKILL.md` segue com `CONTEUDO + ("test_comando_pronto", "test_qa_mock_contrato")` (linha 281); nenhum módulo saiu.
- Sem guarda nova nem mutante: o delta é o merge da develop e a resolução do mapa.
- Locais, um por vez, `FORGE_SUITE_PROCS=1`, load1 abaixo de 10: `tests.test_qa_mock_contrato` 8 OK; `tests.test_comandos_gh_dica` 8 OK; `tests.test_comando_pronto` 3 OK.
- CI do head 94e93932 verde: `gh pr checks 1316` com tudo pass, incluindo `bateria`, `catraca` e as 10 partes da suíte.
- Vermelho antes do verde: inalterado (teste e skill não mudaram no delta); a saída está acima.
