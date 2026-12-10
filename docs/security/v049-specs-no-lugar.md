---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-specs-no-lugar
commit: aae0ce1c9d33cc282992c5f2590a5238cab3f752
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049-specs-no-lugar (E1.1271, PR 1379)

Diff `cf7fddfe..aae0ce1c`: 8 specs de `tests/mutantes/`, `tests/fixtures/mutantes-pendentes.txt` esvaziada e o fragmento do changelog. Nenhum código de produção muda.

## Gatilhos
Gatilhos: prova de guarda de controle do Forge (portão de pareceres do merge-integracao, anexo do portão, aprovação por brief), catraca de teste.

## Ataques do brief
- **A lista vazia esconde spec velha?** Não. A catraca (`tests/test_forge_mutante.py:2035-2042`) compara os achados `o trecho aparece` do `--conferir --todas` com as pendentes nos dois sentidos e exige 400+ specs; o `--todas` confere também o `de` dos equivalentes (`bin/forge-mutante:996-999`) e spec inválida sai rc 2, que reprova (fail-closed). Sonda: a spec `t1-conf-escopo.json` da base no head faz a catraca reprovar com `['tests/mutantes/t1-conf-escopo.json: M14'] != []`; restaurada, `ConferirTodas` 10 OK. `--conferir --todas --rev aae0ce1c`: 0 linhas `o trecho aparece` (base `cf7fddfe`: as 9).
- **Mutante apagado ou equivalente sem guarda?** Nenhum mutante apagado. O M2 de `hooks-corpus-rapido` (equivalente, com `testes`) roda e passa: `M2 · equivalente · bin/forge-testes:209`. A guarda segue provada: a regra larga `RODAM_OS_HOOKS` traz `test_hooks`, e `JUNTO_DO_MODULO` (`bin/forge-testes:185`, mutado por `v047-fixture-pid-sandbox`) traz `REAPROVEITAM_O_LOTE + VOLTA_UNICA` (`:184`). Tirar a guarda exige apagar as duas.
- **Âncora fora da guarda?** Não. Conferi cada ocorrência no commit que criou a spec: M14 `75822b7c` (pareceres da integração, hoje `bin/forge-check:4199`), M17 e M20 `ee608198` (`parecer_de_portao_da_branch`, `:3610` e `:3621`), M2 de pn4 `bd8f2f10` (`:9854`), M5 `1480dcb9` (numstat de `contagens_do_intervalo`, `:2765`), M49 `360186e8` (`:4115`), M7 `928e61b6` (`relogios_do_cartao`, `:7396`) e M15 `928e61b6` (`scripts/suite-paralela.py:743`). Rodei no aae0ce1c: M14, M17, M20 e o M2 de pn4 morreram.

## Detalhe
O M15 (`scripts/suite-paralela.py:743`, filtro de caractere de controle no id gravado) **sobrevive** no aae0ce1c (rodado aqui). O teste fraco é anterior a este PR: na base, a spec nem rodava, porque o `de` era ambíguo. O teste está fora do delta e já tem cartão (ideia SUITE-PARALELA-ID-ESCAPADO). Caminho de ataque realista: o autor de um PR dá a um teste um nome com sequência de escape, que vai ao relatório lido no terminal. Severidade baixa, e a guarda do código segue no lugar. Não bloqueia.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do aae0ce1c todo verde (suíte 1-10, bateria, catraca, instalação); ver o PQ-2 do relatório. Ferramentas: `bin/forge-mutante` (conferir e rodada por id) e unittest local. Sem varredura de segredo ou de dependência, porque o diff não traz segredo, dependência nem workflow.
