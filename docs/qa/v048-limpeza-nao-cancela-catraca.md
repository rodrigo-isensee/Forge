---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-limpeza-nao-cancela-catraca
commit: fa1ee3f3f35601a002e8497da1a566381fca6933
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 LIMPEZA-CANCELA-CATRACA, delta fa1ee3f3 (E14.1445)

Delta desde 6e27d322 (parecer de segurança; o QA anterior aprovou 9c17959d) até fa1ee3f3: `catraca.yml` (filtro da rodada mais nova por evento, ramo e repositório de origem, via env), o teste `test_rodada_mais_nova_so_conta_a_do_mesmo_pr` e os mutantes M6 a M8. Fecha o A2 da segurança. Os critérios anteriores (E14.1395 e E14.1401) seguem aprovados e foram reexecutados.

- ci: não gravada. `gh pr checks 1141` não reportou check algum para o head fa1ee3f3 (CI ainda não rodou); a suíte inteira fica para o check `bateria`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A2: rodada de outro PR, evento ou fork no mesmo sha não reprova esta | test_rodada_mais_nova_so_conta_a_do_mesmo_pr | filtros de evento, ramo e repo; ramo e repo entram por env, não interpolados | passou; cai na base (vermelho); M6, M7, M8 morrem |
| Nenhuma limpeza cancela a Catraca; conferência vermelha com rodada mais nova; passo último | demais testes de test_catraca_limpeza_nao_cancela e test_catraca_rotulo_nao_cancela | cancel-in-progress false, id maior, exit 1, passo último | 19 testes ok; M1 a M5 seguem morrendo |

## Provas
- Testes: `python3 -m unittest tests.test_catraca_limpeza_nao_cancela tests.test_catraca_rotulo_nao_cancela` -> Ran 19 tests, OK.
- Vermelho: `bin/forge-testes --vermelho 6e27d322 --modulos test_catraca_limpeza_nao_cancela` -> `vermelho: base=6e27d322157c head=fa1ee3f3f356`; `test_rodada_mais_nova_so_conta_a_do_mesmo_pr · H=ok · B=falha · prova (asserção)`; contagem: prova=1, não prova (passa na base)=7 (herdados).
- Mutantes: `bin/forge-mutante tests/mutantes/v048-limpeza-nao-cancela-catraca.json` -> M1 a M8 todos `morreu` (M6, M7, M8 em catraca.yml:88). Um mutante por condição de guarda nova (evento, ramo, repo): cobertura completa.
- Limite: o teste é estático (texto do workflow); o jq não está instalado nesta máquina e a filtragem não foi executada contra respostas simuladas. O `--jq` do `gh` usa gojq, que aceita `env.`.
