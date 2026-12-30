---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-automatica
commit: e47954c79f73ad8f4cb3c36adcc603639afe8172
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 2
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052, junção automática na develop (E900.1311, PR 2034)

Reprovado: o CI do head está vermelho e há duas mensagens que faltam ao dono. O laço junta o elegível, um por vez, a ferramenta nasce desligada e desligar para a junção. Nada foi consertado, rotulado ou juntado. O botão nunca foi criado no HOME real, e nenhum disparo rodou contra o GitHub.

`gh pr checks 2034` no head: `suíte (python 3.12, parte 1/10)` e `bateria` em `fail`. Os demais, mutação das specs do diff inclusa, `pass` ou `skipping`. Por isso não há linha `ci:`.

afrouxamento real: sim, só com o botão ligado: um PR aprovado e verde entra na develop sem um agente decidir, e o botão e os status estão ao alcance de quem usa a mesma máquina e conta (o corpo do PR deixa isso para o próximo corte). Desligada, como é entregue, o `--disparo` fica mais restrito.

## Achados
- A1 (bloqueante) bin/forge-testes:309 · CI vermelho: os 2 módulos novos na regra do forge-fechar tiram test_fechar_ensaio_igual do corte local e derrubam test_plano_roda_o_teste_certo (reproduzido). Correção mínima: tirar os 2 da regra; sondado, o módulo volta a 8 de 8.
- A2 (bloqueante) bin/forge-fechar:2249 · no --laco --disparo, PR vermelho ou em conflito com commit de menos de 2 h sai sem mensagem: "Laço: 0 grupo(s), código 0" (reproduzido). Correção: com automatico=1, imprimir "PR #n: check vermelho ou em conflito; fica de fora" antes do continue.
- A3 (bloqueante) bin/forge-fechar:2235 · desligada, a mensagem não dá o comando para ligar, e o corpo do PR só traz o de desligar (rm). Correção: incluir "para ligar: echo ligada > <arquivo>" na mensagem e no corpo do PR.
- A4 (recomendado) bin/forge-fechar:3533 · merge feito e gh fora logo depois: o PR entra na develop sem linha no .log, e a rodada seguinte não a grava (reproduzido). Sem junção dupla nem linha falsa. Sugestão: registrar a junção como "não confirmada" antes de parar.
- A5 (recomendado) tests/test_forge_git.py:351 · test_pasta_neutra_fora_do_tmpdir_do_agente caiu no CI (parte 1/10) e passa isolado aqui; o diff não toca o módulo e a causa não foi confirmada. Se repetir depois do A1, investigar antes de seguir.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 Desligada não junta | CT-01 | arquivo ausente | passou |
| CA-2 Desligada diz como ligar | CT-01 | mensagem | falhou (A3) |
| CA-3 Ligada junta o elegível, um por vez | CT-02 | dois PRs | passou |
| CA-4 Uma linha por junção com PR, head, merge e checks | CT-02, CT-06 | queda do gh | passou no caminho normal; falha na queda (A4) |
| CA-5 Cada recusa com mensagem que o dono entende | CT-07 a CT-10 | um motivo por vez | falhou no vermelho e no conflito (A2) |
| CA-6 O segundo é conferido contra a develop nova | CT-03 | conflito trazido pelo primeiro | passou, com o limite abaixo |
| CA-7 Desligar no meio para a junção | CT-04, CT-05 | entre dois PRs e na espera | passou |
| CA-8 O dono liga e desliga com os comandos do corpo do PR | CT-11 | ligar | falhou (A3) |
| CA-9 Queda do gh não junta duas vezes nem registra falso | CT-06 | merge aceito e resposta perdida | passou |

## Cenários e resultado real
Os cenários CT-01 a CT-04, CT-06, CT-07, CT-08 e CT-10 rodaram o `forge-fechar` real, do laço ao item, com `gh` e `forge-check` falsos, merge de verdade num remoto de teste, HOME de teste e sem branch local dos PRs.

- CT-01: `mescla automática DESLIGADA (<arquivo> não diz ligada): nada a fazer.`, saída 0, nenhuma leitura de PR, nenhum merge.
- CT-02: dois PRs elegíveis, dois merges presos ao head, um depois do outro, duas linhas no `.log`, saída 3 (limpeza pendente). Rodada repetida com a lista velha: a trava por PR recusa os dois, sem segundo merge.
- CT-03: o segundo PR mudava o mesmo arquivo do primeiro de outro jeito: `parou no passo 2b: o merge de origin/develop em melhoria/y tem conflito`, um merge só. Limite, por desenho do script: sem conflito e sem arquivo em comum, o segundo entra com os checks do head dele, rodados na base anterior; antes dele, o script exige o CI do push da develop verde.
- CT-04: botão apagado durante a primeira junção: o segundo para no passo 3c, DESLIGADA.
- CT-05: botão trocado na última leitura antes do merge: para no passo 6 (`tests/test_fechar_disparo.py`).
- CT-06: `gh` cai logo depois de aceitar o merge: `não reli o PR #1: confira no GitHub se ele foi juntado`, um merge, `.log` vazio. Com o `gh` de volta, só o PR 2 é juntado.
- CT-07: develop vermelha: `parou no passo 6b: a develop está vermelha no <sha> (run 1 failure)`, nenhum merge.
- CT-08: check pendente até o fim do prazo: `parou no passo 4: checks ainda pendentes após 5s`, nenhum merge.
- CT-09: rascunho, rótulo, arquivo do portão e arquivo em comum: mensagens lidas no código e nos testes `test_rascunho_para`, `test_rotulo_afrouxa_regra_para`, `test_arquivo_do_portao_vai_ao_manual_mesmo_com_o_rotulo` e `test_base_que_andou_em_arquivo_do_pr_vai_a_mao_sem_enviar_nada` (este rodado aqui). Cada uma nomeia o motivo. Falta de parecer no laço: `pareceres do pedido <p> não aprovados no head` (`tests/test_fechar_laco.py`).
- CT-10: um PR com check vermelho e outro em conflito, commit recente: só o cabeçalho e `Laço: 0 grupo(s), código 0.` (A2).
- CT-11: corpo do PR lido: traz o caminho, a palavra `ligada` e o `rm`; o comando de ligar está só em `docs/fechamento-integrador.md`.
- Formato real do status: a expressão `--jq` de `exigir_pareceres`, rodada por GET num commit revisado do repositório, devolveu os três contextos `parecer-*`, `success`, conta dona e `aprovado`.

## Provas
- `tests/test_fechar_disparo.py`, só em parte (máquina com CPU limitada, cerca de 14 s por caso; o módulo inteiro passou de 165 s e foi interrompido): `LacoDoDisparo` e 6 casos de `Disparo`, 9 testes, OK. O módulo inteiro é do CI.
- Vermelho antes do verde, amostra à mão (o `forge-testes --vermelho` roda o módulo inteiro e não cabia no prazo):

```
vermelho: base=01d3db6d1c49 head=e47954c79f73 voltou=bin/forge-fechar
FAIL: test_desligado_o_laco_nao_le_nada_e_sai_com_zero
FAIL: test_sem_o_arquivo_do_dono_o_disparo_esta_desligado
FAIL: test_o_status_fica_no_commit_revisado_e_nao_no_head
FAIL: test_a_juncao_grava_uma_linha_e_nao_limpa
Ran 4 tests in 24.590s
FAILED (failures=4)
```

- Mutação: check-runs `mutação (specs do diff)` do head verdes. `bin/forge-mutante --cobertura --base 01d3db6d1c49`: uma linha sem mutante, `bin/forge-fechar:3177`, que é só declaração `local`.
