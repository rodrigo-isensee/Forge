---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-tres-pareceres
commit: 0852ebdf22ddfd7da68d61bafb67b8d2797c3307
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.745, PR 1057, E14.727)

## Achados
- A1 (recomendado) tests/catraca.py:2319 · a exceção do dependabot (ADR 0008) segue antes do modo pareceres e passa PR para a develop sem parecer; a decisão diz "todo PR, sem exceção" e o changelog repete "todo PR". Pergunte ao dono se ela fica (D 08:13: ambíguo, pergunte); se fica, o changelog a cita.
- A2 (recomendado) tests/catraca.py:2226 · `ja_ditos` só tira ": parecer: o último"; o `riscos-aceitos` sem aceite sai duas vezes na develop (cmd_pr e pareceres_que_nao_aprovam), e o teste em tests/test_catraca.py:2939 passou de `len == 1` para `assertTrue`, escondendo a duplicata. Tirar toda linha ": parecer:" e voltar a contar 1.
- A3 (recomendado) tests/catraca.py:2184 · o `bin/forge-check pr` (forge-fechar, hook parecer) segue exigindo pela classe: num PR classe T ele diz aprovado sem QA e segurança e a catraca espera. Cartão para alinhar `exigidos_do_pr` na develop, uma fonte só.

## Parecer
Aprovado. Faz o que o E14.727 pede: na base develop todo arquivo do diff conta, o `cmd_pr` exige review, QA e segurança (o QA deixa de ser filtrado na develop), o ausente segue espera amarela e o reprovado segue vermelho; fora da develop o comportamento é o da base (os casos `melhoria/outra` o fixam).

Testes protegidos que mudam de sentido: nenhum afrouxa a regra. `test_pr_que_nao_toca_codigo_sensivel_passa`, `test_nao_regressao_sem_parecer_e_sem_arquivo_sensivel_passa`, `test_toca_hooks_com_review_aprovado_passa_na_develop_e_exige_qa_na_homolog` e `test_nao_regressao_parecer_mais_novo_aprovado_substitui_o_reprovado` ficam mais estritos na develop e guardam o sentido antigo fora dela; os de segurança e QA reprovados seguem com uma violação vermelha, agora pelo `cmd_pr` (R-REVIEW com o R-SEGURANCA/R-QA no detalhe). O único enfraquecimento de asserção é o da contagem do `riscos-aceitos` (A2), que não muda o veredito. Nenhum teste saiu.

`EsperaNaoEVermelho.pareceres` passou a base padrão para `melhoria/outra`: rodei a classe com a base develop (sonda local) e as 5 diferenças são só de texto da mensagem; nenhum rc caiu de 1 para 3 ou 0, e os quatro casos `_na_develop` novos fixam os rc da develop.

Mutantes M1 a M8 mortos no head (M5 morre por IndexError do `gatilhos_de_seguranca[0]`, o que prova a guarda); `--cobertura --base cb885d9a` sem condição descoberta, a isenta justificada. O `exigir_os_tres` troca o global de uma instância nova do módulo (cada `forge_check()` carrega a sua) e só o `cmd_pr` o lê no caminho da catraca. `tests/catraca.py` é PROTEGIDO: o rótulo `afrouxa-regra` do dono continua exigido para o merge; o conteúdo, por esta leitura, aperta a regra. Suíte do item: as classes Pareceres, ParecerReprovadoBarraSempre e EsperaNaoEVermelho (84 testes) rodadas no `commit:`.
- ci: 0852ebdf22ddfd7da68d61bafb67b8d2797c3307 verde
- suíte: 0852ebdf22ddfd7da68d61bafb67b8d2797c3307 rc=0 módulos=test_catraca
