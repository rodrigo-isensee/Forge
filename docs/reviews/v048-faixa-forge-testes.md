---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-forge-testes
commit: 7b2b563bcda696855d6f79e1c12d3af963a07fee
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048, faixa bin/forge-testes (PR 1012, 1.ª rodada, E14.368)

Escopo: AFETADOS-LOCAIS (E14.341). O módulo de teste que vem no diff passa a rodar o próprio plano (ele, o fecho de importação, JUNTO_DO_MODULO, quem cita o caminho dele e quem varre tests/), e o módulo apagado segue na suíte completa. 36 linhas de código, um comportamento só, abaixo do teto H1.

## Achados
- A1 (bloqueante) tests/test_afetados_catraca_custo.py:121 · CI vermelho no head: o tests/test_forge_testes.py novo entra pela convenção no plano de bin/forge-testes, e o teste ainda espera {"test_testes_tocados"}. Realinhe a expectativa no mesmo PR; o teste falha também localmente.
- A2 (bloqueante) bin/forge-testes:435 · o plano deixa de fora quem roda o módulo pelo nome pontuado: test_fechar_tmp roda "test_fechar_pr_numero.PrPorNumero..." num subprocesso e não entra no plano de tests/test_fechar_pr_numero.py. Cite também o nome do módulo seguido de "." e escreva o teste do ramo.

## Sondas
- S1 · tests/test_afetados_catraca_custo.py, LimiteLocal.test_testes_do_arquivo_mudado, no 7b2b563b (CI, run 46259557548, parte 5/5, e local) · espera: OK · obtido: FAIL, sobra 'test_forge_testes'
- S2 · planejar(["tests/test_fechar_pr_numero.py"]) no 7b2b563b · espera: test_fechar_tmp no plano · obtido: dirigido com 12 módulos, sem test_fechar_tmp
- S3 · renomear PrPorNumero.test_saida_do_create_sem_numero_para_com_a_mensagem_do_pr_criado numa cópia e rodar tests.test_fechar_tmp · espera: OK, se não depende dele · obtido: FAILED (failures=1); no 7b2b563b sem a troca: OK

## Verificação
- ci: 7b2b563bcda696855d6f79e1c12d3af963a07fee vermelho (run 46259557548: `suíte (python 3.12, parte 5/5)` falhou em test_afetados_catraca_custo, ver A1). O descendente 2575007b só traz o parecer de segurança, então o CI dele vai dar o mesmo resultado.
- Mutantes declarados, rodados com `bin/forge-mutante --processos 1`: v048-faixa-forge-testes M1 a M6 morreram; v047-mapa-testes M1 morreu por erro do teste, como já morria na base (`achado[1]` com `achado` None); v047-mapa-testes-2 M10 morreu. O realinhamento das duas specs antigas não esconde mutante vivo.
- Testes do diff rodados localmente: `tests.test_forge_testes`, `tests.test_testes_tocados.Mapa`, `MapaCobreImportacaoEVarredura` e `Execucao.test_arquivo_novo_nao_versionado_conta`: 28 testes, OK.
- Sonda ampla: procurei os módulos de tests/ que citam o nome de outro módulo e não estão no plano dele. Quase todos são comentários ou nomes de módulos de brinquedo em repositórios falsos. A única dependência de verdade é a do A2.

## Parecer
Reprovado. A estrutura está boa: o `fecho_de_importacao` sai do `quem_importa` sem duplicar código, a guarda do apagado e do módulo fora de pacote tem teste do ramo de falha, e há um mutante por guarda nova. Os dois testes renomeados de tests/test_testes_tocados.py trocam a opção C da M8 pela ordem do dono de 27/11; o rótulo é do dono (R-CONFORMIDADE). Faltam duas coisas. A1: o CI do head está vermelho, e o realinhamento de test_afetados_catraca_custo.py:121 basta. A2: o plano não cumpre o critério de levar quem depende do módulo de teste mudado, porque a citação pelo nome pontuado (execução por `python -m unittest <módulo>.<Classe>`) fica de fora. A correção é uma agulha a mais no `citam`, com um teste de brinquedo e um mutante. Na volta, revalido só o delta.
