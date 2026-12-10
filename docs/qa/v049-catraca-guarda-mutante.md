---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-guarda-mutante
commit: cbd9a88b1d131c98f733192c1a974dc45d1c5898
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: catraca cobra mutante do protegido em tests/ (PR 1259, E1.586)

- ci: cbd9a88b1d131c98f733192c1a974dc45d1c5898 verde via be800e8baaef72baacffa7d49c26038bd43fbae3 (descendente só com o parecer de review; `gh pr checks 1259`: bateria (pareceres, passos, python 3.14, suíte verde, verificações longas), suíte partes 1 a 10, teto de pulados, instalação e catraca (conferência) em pass; só os checks de espera de parecer e de rótulo pendentes)

## Escopo testado
Diff `d2dd4dd2..cbd9a88b`: `tests/catraca.py` (uma linha de guarda em `guardas_do_diff`: o PROTEGIDO de `tests/` entra na regra do mutante declarado, apesar do filtro `TESTE`), `tests/test_catraca.py` (1 teste), `tests/mutantes/v049-catraca-guarda-mutante.json` (1 mutante), fragmento de changelog. Sem especificação de UX; o critério é o do cartão CATRACA-NAO-COBRA-MUTANTE-NEM-RAMO-DE-FALHA (R-QA: guarda mudada sem mutante reprova).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Guarda mudada em `tests/catraca.py` e `tests/neutralidade.py` sem mutante reprova (R-QA) | `GuardasDosHooks.test_guarda_do_protegido_em_tests_entra_na_regra` | PROTEGIDO de tests/ contra o filtro TESTE; as duas entradas da lista | passou; único teste que prova na base |
| Com spec declarando um mutante por arquivo, passa | mesmo teste (segunda metade) | spec presente cobre os dois arquivos | passou |
| Teste comum em `tests/` continua fora da regra | `test_guarda_...` existente (`tests/test_hooks_x.py`) | `TESTE` ainda exclui o não protegido | passou, sem mudança de comportamento |
| Controle fora de tests/ continua dentro | `test_guarda_em_codigo_de_controle_fora_de_hooks_entra_na_regra` | ramo `not TESTE` do `or` | passou |

## Vermelho antes do verde
Comando: `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho d2dd4dd2 --modulos test_catraca` (rodado sobre a cópia do head be800e8b, que difere de cbd9a88b só no parecer de review). Saída 0. Última linha: `contagem: não prova (passa na base)=508; prova (asserção)=1`. Nenhum teste cai no HEAD. O início da saída (`vermelho: base=… head=…`) foi cortado pelo `tail -25` da execução e não foi reproduzido; o veredito e a contagem são os da ferramenta.

## Bordas e cobertura das linhas mudadas
- Linha de código mudada: uma (a compreensão em `guardas_do_diff`). Os dois ramos do `or` têm teste: `startswith(PROTEGIDOS)` (teste novo, dois arquivos) e `not TESTE` (testes existentes de hook, bin e scripts); o ramo "teste não protegido fica de fora" tem teste existente. Sem linha descoberta.
- Arquivo não Python sob PROTEGIDOS (workflows, CODEOWNERS): segue barrado por `e_python`, igual a antes; sem mudança de comportamento.
- Prefixo textual (`tests/catraca.py` como prefixo): sem arquivo real que o estenda; sem risco observado.
- Campo ausente ou entrada inválida: a mudança não lê campo novo; a falha do `forge_check()` continua falhando fechada (ramo anterior, intocado).
- A spec tem 1 mutante, e o mutante troca `PROTEGIDOS` por `()`, o que remove exatamente o ramo novo; o teste nomeado nele é o que prova na base.

## Mutação
Nenhum mutante rodado aqui, por ordem do brief; a mutação do mutante GM-M1 é do CI.

## Resultado
Aprovado. Nenhum bug aberto.
