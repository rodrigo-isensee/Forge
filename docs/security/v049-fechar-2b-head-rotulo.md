---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-2b-head-rotulo
commit: 5a49eab4bc066f3f2125ffb180f274ec862d2430
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (FECHAR-2B-HEAD-NOVO-E-ROTULO-EM-LACO, PR 1254, E1.559)

Gatilhos: controle do Forge (`bin/forge-fechar`, passo 2b: merge da base, validade dos pareceres no head novo, parada pelo rótulo afrouxa-regra).

- ci: 5a49eab4bc066f3f2125ffb180f274ec862d2430 verde
- detalhe: run CI 47546670599, Catraca 47546670578 e Obsoletas 47546670726 no head revisado, todas success (suíte 10/10, bateria, instalação, teto de pulados, catraca); só a `bateria (espera parecer)` pendente, à espera dos pareceres.
- rodado aqui, no head revisado: `tests.test_fechar_2b_head_rotulo`, `tests.test_fechar_base_andou`, `tests.test_fechar_rotulo_perdido` (65 testes, OK).

## Achados
- A1 (recomendado) bin/forge-fechar:1409 · não explorável: `git patch-id --stable` tira os espaços, então uma linha de contexto que a base só reindentou dá o mesmo id e o 2b grava "sem mudança no patch" (sonda local: ids iguais). A base só tem texto revisado; vira cartão: `--verbatim`, que para no caso (falha fechada).

## Sondas

## Leitura
- Diff d2dd4dd2..5a49eab4: `bin/forge-fechar` (+46/-7), um teste novo, três testes ajustados, mutantes e o fragmento do changelog.
- Contornar a trava: a mudança só acrescenta paradas. `trazer_a_base` (`bin/forge-fechar:1379-1388`) passa a comparar o patch antes de escrever, e diferença para sem enviar; antes dela, o head novo herdava os pareceres sem conferência (F3). A parada pelo rótulo continua parada nos dois caminhos (`bin/forge-fechar:1464-1468`): o caminho "sem arquivo em comum" só manda avisar o dono, que junta pelo GitHub (decisão 2a do dono); o script não mescla nem aplica rótulo.
- Leitura que falha: `merge-base`, os dois `diff-tree` de `patch_de` e os dois de `arquivos_em_comum` saem com 1 e viram `die` ou `return 1` com mensagem própria (`bin/forge-fechar:1382-1384`, `:1408`, `:1416-1417`, `:1462-1463`). A falha do `patch-id` também para, pelo `set -euo pipefail` (`bin/forge-fechar:120`): o pipeline devolve o erro, e as duas falhas não viram dois vazios iguais. T4 e T7 provam as leituras; a do `patch-id` não tem teste próprio (cobertura pelo `pipefail`).
- Valor forjado: o head comparado é `remoto_sha`, o head conferido (`bin/forge-fechar:2353`); a base é a do servidor, conferida antes (`bin/forge-fechar:1426-1429`); a árvore do merge-tree passa pela regex de sha (`bin/forge-fechar:1381`). A linha "pareceres de X valem para Y" só vai ao log: nenhum código a lê como prova. Nomes de arquivo na frase da parada saem com `core.quotepath=on` (caractere de controle escapado). Rótulo que o GitHub diz ter sem ter: o 2b para (falha segura); rótulo que diz não ter: cai no `trazer_a_base`, agora com a conferência do patch.
- Ataques do corpo do PR conferidos com o teste de cada um: T1 `HeadNovoNo2b.test_merge_que_muda_o_patch_para_sem_enviar`; T2 `test_fechar_base_andou.Teste.test_h4_renomeio_pela_base_muda_o_patch_e_para_sem_enviar`; T3 `test_mesmo_arquivo_longe_do_patch_traz_e_grava_que_os_pareceres_valem`, `test_outro_arquivo_traz_e_grava_que_os_pareceres_valem` e `test_h4_arquivo_em_comum_sem_conflito_traz_a_base_e_recomeca`; T4 `HeadNovoNo2b.test_leitura_que_falha_para_sem_enviar`; T5 `RotuloNo2b.test_sem_arquivo_em_comum_diz_que_o_dono_junta_e_nao_pede_envio`; T6 `RotuloNo2b.test_com_arquivo_em_comum_lista_e_pede_trazer_a_base`; T7 `RotuloNo2b.test_comparacao_dos_arquivos_que_falha_para`. Todos rodados aqui, verdes.

Afrouxa: não. Nada afrouxa regra com ID; a mudança aperta o F3.

## Detalhe dos achados
A1 · evidência: `bin/forge-fechar:1409` (`git patch-id --stable`; o comentário em `:1404` assume que "espaços não contam"). Sonda local num repositório descartável: a branch soma uma linha dentro de um bloco; a base reindenta uma linha a duas de distância (dentro das 3 de contexto); o merge-tree sai limpo e os dois patch-ids saem iguais, embora o contexto lido pelos revisores tenha mudado. Caminho de ataque: não há realista, porque o texto da base entra na develop só por PR com pareceres, e o resultado do merge é só texto já revisado; o risco é a linha "sem mudança no patch" afirmar algo que não vale à risca. Severidade: baixa. Correção mínima: `git patch-id --verbatim` no lugar de `--stable` em `patch_de` (o git do ambiente aceita a opção; número de linha segue fora do id) e o comentário de `:1404` acompanhando; a reindentação passa a parar o 2b, que é falha fechada. Esforço: P. Dono: o autor do `bin/forge-fechar` (cartão).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, os testes afetados, uma sonda local de `git patch-id` num repositório descartável, o CI do PR. Varredura de segredos, de dependências e de workflows não se aplica (diff sem segredo, dependência nem workflow).
