---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-publicacao-com-status
commit: d00f1669eba1d3da56b498d5e4219aae7b70501a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, revalidação da volta 2 (PR 2131, E900.2096)

Delta lido: `84218c607cbffdd2ea35e69df8da9c39311ce63f..d00f1669eba1d3da56b498d5e4219aae7b70501a`.

O delta não muda comportamento: é um arquivo novo, `tests/mutantes/v052-publicacao-com-status-2.json` (36 linhas, PS17 a PS19). Nenhum código de produção e nenhum teste muda.

afrouxamento real: não. A volta só declara mutantes a mais; nenhuma guarda, regra ou teste sai ou enfraquece.

- ci: d00f1669eba1d3da56b498d5e4219aae7b70501a verde

No head, os check-runs estão concluídos e sem falha (os pulados são os de push na `develop`), com suíte em 10 partes, teto de pulados, instalação e mutação. A `catraca (conferência)` diz "espera (só há mudança em arquivo protegido e falta o rótulo do dono)". Seguem pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

Correção da rodada 2: a `catraca (conferência)` de 84218c607 estava vermelha por `R-QA`, guarda mudada sem mutante (bin/forge-check:4036 e bin/forge_pareceres.py:397). A rodada 2 registrou o ponto como A3 recomendado e disse que a `catraca` só aguardava o rótulo; as duas coisas estavam erradas, e o ponto bloqueava. PS17 a PS19 o resolvem, e o log da `catraca` no head não traz mais `R-QA`.

## Situação dos achados
Nenhum achado novo. As linhas ficam nas rodadas anteriores, sem mudança: A1 resolvido na volta 1; A3 resolvido nesta volta (PS17 a PS19); A2 (HTTP 403 por limite de taxa) segue aberto, recomendado.

## Mutantes da volta 2
Saída do CI do PR (jobs 165170079497, 165170079495 e 165170079375). O `rev=` é o commit de merge do PR que o CI testa, não o head.

```
base=49740a7dbacce91d6437939074ebe30b5c12a145 mb=49740a7dbacce91d6437939074ebe30b5c12a145 rev=992e9f9f6ab2bdd72185db89c967d2368abefc60
PS1, PS2, PS3, PS4, PS5, PS6, PS8, PS9, PS10, PS11, PS12, PS13, PS14, PS15, PS16 · morreu
PS7 · morreu · (erro) o teste declarado deu erro sob o mutante e passa sem ele
PS17 · morreu · bin/forge-check:4036
PS18 · morreu · bin/forge-check:4036
PS19 · morreu · bin/forge_pareceres.py:397
EV9, EV10, EV11, EV12, EV13, EV14, EV15, EV16 · morreu
```

`bin/forge-mutante --cobertura --base 49740a7dbacce91d6437939074ebe30b5c12a145` no head, sem rodar mutante: nenhuma linha `sem mutante`; as linhas de condição mudadas saem `coberta` (bin/forge-check:4036, 4046 e 4892; bin/forge_pareceres.py:383, 385, 386, 390, 396 e 397). `--conferir` com a mesma base: o trecho de cada spec do diff está no lugar.

Não há teste novo no delta; o vermelho antes do verde da rodada 2 vale. Suíte completa e mutação não rodaram nesta máquina.

## Rodada 2 (E900.2087), sem mudança

# QA: v052, revalidação da volta 1 (PR 2131, E900.2087)

Delta lido: `347caa3a32addba121e966b546f306e88a61db8b..84218c607cbffdd2ea35e69df8da9c39311ce63f`.

afrouxamento real: não. A volta muda a mensagem e a causa da recusa. `SEM_CONFIRMACAO` é um falso, como o `False` anterior, e só suprime a causa do brief selado. Os erros a mais capturados (`ValueError`, `RecursionError`) terminam em recusa. Nenhum caso que a rodada 1 recusava passa a ser aceito nas sondas.

- ci: 84218c607cbffdd2ea35e69df8da9c39311ce63f verde

Check-runs de `gh pr checks 2131` concluídos e verdes, com suíte em 10 partes, teto de pulados, instalação e mutação; `bateria` e `catraca` aguardam parecer e rótulo. Os status `parecer-review` e `parecer-seguranca` são vereditos de outros portões, não checks do CI, e este parecer não os leu nem os reavalia.

A1 da rodada 1 (mensagem mandava conferir a rede em HTTP 401 e 404): resolvido nesta volta (S17 e S18).

## Achados

- A2 (recomendado) bin/forge_pareceres.py:40 · HTTP 403 por limite de taxa sai como leitura recusada e manda conferir a conta do `gh`; o motivo entre parênteses diz o limite, e o parecer segue recusado
- A3 (recomendado) bin/forge-check:4036 · `--cobertura` aponta sem mutante os operandos do `or` desta linha e o `forma.search` de bin/forge_pareceres.py:397; os dois só escolhem a mensagem da recusa, sem mudar a decisão

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 confirmado segue aceito | S10, S21, `test_status_verdadeiro_vale_com_uma_leitura_por_parecer` | uma leitura por parecer | passou |
| CA-9 status que não bate tem a causa certa | S11, S12, `test_linha_sem_status_no_github_segue_fora`, `test_reprovado_mais_novo_no_github_segue_fora` | sem status e outra publicação | passou |
| CA-10 sem rede manda conferir a rede | S13, S22, `test_github_sem_resposta_segue_fora_e_diz_que_faltou_a_rede` | rede | passou |
| CA-11 `origin` ilegível tem a correção dele | S14, `test_origin_ilegivel_manda_apontar_o_origin` | zero chamadas | passou |
| CA-12 registro ilegível tem a correção dele | S15, `test_registro_ilegivel_manda_conferir_o_registro` | zero chamadas | passou |
| CA-13 HTTP 401 e 404 não viram falta de rede | S17, S18, `test_recusa_do_github_manda_conferir_a_conta` | recusa do GitHub | passou |
| CA-14 nunca publicado segue com a causa do selo | S16, `test_sem_linha_no_registro_segue_com_a_causa_do_selo` | sem linha | passou |
| CA-15 resposta sem fim recusa sem erro cru | `test_numero_ou_aninhamento_sem_fim_recusa_com_a_mensagem` (CI e vermelho) | tamanho | passou |

## Sondas
- S10 · review, QA e segurança confirmados na volta · espera: rc=0 · obtido: rc=0, 3 chamadas, nenhuma recusa
- S11 · registro sem status · espera: recusa com republicar · obtido: rc=1, "o GitHub respondeu e não tem o status dela", sem a causa do selo
- S12 · status mais novo de outra publicação · espera: recusa com republicar · obtido: rc=1, "o status mais novo no GitHub é o de outra publicação"
- S13 · gh sem rede · espera: recusa com conferir a rede · obtido: rc=1, "sem resposta do GitHub", sem a causa do selo
- S14 · `origin` fora de https e ssh · espera: recusa com apontar o `origin` · obtido: rc=1, "o `origin` não se lê", 0 chamadas
- S15 · registro é uma pasta · espera: recusa com conferir o arquivo · obtido: rc=1, "o registro local não se lê", 0 chamadas
- S16 · parecer nunca publicado · espera: causa do selo, como antes · obtido: rc=1, "não tem brief selado do portão", 0 chamadas
- S17 · gh responde HTTP 401 · espera: recusa sem mandar conferir a rede · obtido: rc=1, "o GitHub recusou a leitura", manda `gh auth status`
- S18 · gh responde HTTP 404 · espera: recusa sem mandar conferir a rede · obtido: rc=1, "o GitHub recusou a leitura", manda `gh auth status`
- S19 · gh responde HTTP 403 por limite de taxa, e HTTP 502 · espera: recusa · obtido: rc=1; 403 como leitura recusada (A2); 502 como resposta que não se lê
- S20 · erro de proxy recusado, texto de gh · espera: conferir a rede · obtido: rc=1, "sem resposta do GitHub"
- S21 · parecer real da rodada 1, registro e GitHub reais, só leitura · espera: confirmado; sha256 trocado e commit inexistente, não · obtido: True; False e False
- S22 · gh real com o proxy numa porta fechada · espera: conferir a rede · obtido: False, "sem resposta do GitHub", "confira a rede e rode de novo"

## Cenários e resultado real
- Sonda própria: `forge-check entrega` como processo, com `gh` de mentira, sobre `git archive` do head 84218c607; 12 testes, 0 falhas e 0 erros (S10 a S20). Os repositórios temporários vêm do apoio de `tests/test_forge_check_entrega.py`.
- S21 e S22 chamam `confirmado_no_github` do head; não rodam o `entrega` inteiro sobre um PR real.
- Registro trocado por atalho não foi sondado de novo: um hook desta sessão recusou o comando que o criava; o caso é o `test_registro_por_link_segue_fora`, verde no CI.
- Suíte completa e mutação não rodaram nesta máquina.

Vermelho antes do verde, `bin/forge-testes --vermelho 347caa3a32addba121e966b546f306e88a61db8b --modulos test_forge_check_entrega` (rodado no commit local do parecer anterior, com o código de 84218c607; aqui só as linhas que provam e a contagem):

```
vermelho: base=347caa3a32ad head=a8b0434beee4 módulos=test_forge_check_entrega (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_pareceres.py, changelog.d/v052-publicacao-com-status.md, docs/qa/v052-publicacao-com-status.md
test_github_sem_resposta_segue_fora_e_diz_que_faltou_a_rede · H=ok · B=falha · prova (asserção)
test_linha_sem_status_no_github_segue_fora · H=ok · B=falha · prova (asserção)
test_numero_ou_aninhamento_sem_fim_recusa_com_a_mensagem · H=ok · B=falha · prova (asserção)
test_origin_ilegivel_manda_apontar_o_origin · H=ok · B=falha · prova (asserção)
test_recusa_do_github_manda_conferir_a_conta · H=ok · B=falha · prova (asserção)
test_registro_ilegivel_manda_conferir_o_registro · H=ok · B=falha · prova (asserção)
test_reprovado_mais_novo_no_github_segue_fora · H=ok · B=falha · prova (asserção)
test_resposta_fora_do_contrato_segue_fora · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=68; prova (asserção)=8
```

`test_sem_linha_no_registro_segue_com_a_causa_do_selo` passa na base por guardar o comportamento que não muda.

## Mutantes
Saída do CI do PR (jobs 165151552254 e 165151552204). O `rev=` é o commit de merge do PR que o CI testa, não o head.

```
base=49740a7dbacce91d6437939074ebe30b5c12a145 mb=49740a7dbacce91d6437939074ebe30b5c12a145 rev=c42bcf11ac6cf7206ac5723aea38e7b16cea82dc
PS1, PS2, PS3, PS4, PS5, PS6, PS8, PS9, PS10, PS11, PS12, PS13, PS14, PS15, PS16 · morreu
PS7 · morreu · (erro) o teste declarado deu erro sob o mutante e passa sem ele
EV9, EV10, EV11, EV12, EV13, EV14, EV15, EV16 · morreu
```

`bin/forge-mutante --cobertura --base 49740a7dbacce91d6437939074ebe30b5c12a145` (checagem sem rodar mutante):

```
sem mutante · bin/forge-check:4036 · operando pareceres.recusar_por_erro(selo, e)
sem mutante · bin/forge-check:4036 · operando SEM_CONFIRMACAO
por quê · bin/forge-check:4036 · tests/mutantes/v052-publicacao-com-status.json:PS14 · muda outra condição
sem mutante · bin/forge_pareceres.py:397 · forma.search(motivo)
```

Não são linhas de guarda: o resultado de `recusar_por_erro` é sempre falso, e a decisão de não ancorar na linha 4036 tem o PS14. A linha 397 escolhe a causa e a correção, com PS16 sobre uma das formas. Por isso A3 fica recomendado e não bloqueia.

## Rodada 1 (E900.2070), sem mudança

# QA: v052, publicação confirmada pelo status (PR 2131, E900.2070)

afrouxamento real: não. A condição nova entra com `and` no fim da conferência da volta; nenhuma condição de produção sai. Na base, a sonda aceita os casos sem status, reprovado mais novo, sem rede, `gh` ausente e resposta quebrada; no head, recusa todos.

- ci: 347caa3a32addba121e966b546f306e88a61db8b verde

Check-runs de `gh pr checks 2131` concluídos e verdes, com suíte em 10 partes, teto de pulados, instalação e mutação; `bateria` e `catraca` aguardam parecer e rótulo. O status `parecer-review` é veredito de outro portão, não check do CI, e este parecer não o leu nem o reavalia.

## Achados

- A1 (recomendado) bin/forge_pareceres.py:377 · a mensagem manda conferir a rede também quando a causa é outra (HTTP 401 ou 404); a causa sai entre parênteses, e o parecer segue recusado

## Critério → teste → resultado
Plano: um caso por obrigação de E900.1902 e do brief, mais a amostra de pareceres reais.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 status confirmado conta | S1, S8, `test_status_verdadeiro_vale_com_uma_leitura_por_parecer` | uma leitura por parecer | passou |
| CA-2 registro sem status não conta | S2, `test_linha_sem_status_no_github_segue_fora` | lista vazia | passou |
| CA-3 status sem registro não conta | S3 | registro vazio | passou |
| CA-4 vale o status mais novo | S4, `test_reprovado_mais_novo_no_github_segue_fora` | ordem | passou |
| CA-5 sem resposta não conta e a mensagem diz | S5, S6, `test_github_sem_resposta_segue_fora_e_diz_que_faltou_a_rede` | rede, `gh` ausente | passou |
| CA-6 resposta quebrada não conta nem derruba | S7, `test_resposta_fora_do_contrato_segue_fora` | vazio, cortado, tipos errados | passou |
| CA-7 só a conta dona, o papel e o commit | `test_status_de_outra_conta_nao_vale_nem_tira_o_da_dona`, `test_status_de_outro_papel_ou_de_outro_commit_segue_fora` | permissão | passou |
| CA-8 parecer real publicado segue confirmado | S9 | dado real | passou |

## Sondas
- S1 · volta com status e registro (base e head) · espera: rc=0 nos dois · obtido: base rc=0 sem chamar o gh; head rc=0 com 1 chamada
- S2 · registro sem status · espera: head recusa · obtido: base rc=0 (aceita); head rc=1
- S3 · status sem registro · espera: recusa nos dois · obtido: base rc=1; head rc=1 sem chamar o gh
- S4 · status reprovado mais novo, também registrado · espera: head recusa · obtido: base rc=0; head rc=1
- S5 · gh sem rede · espera: head recusa e diz a falta de resposta · obtido: base rc=0; head rc=1 com a mensagem, sem traceback
- S6 · gh ausente do PATH · espera: head recusa · obtido: base rc=0; head rc=1 com FileNotFoundError na mensagem, sem traceback
- S7 · 401, 404, vazio, JSON cortado, HTML, bytes, objeto, lista plana, URL numérica, campos nulos · espera: head recusa · obtido: base rc=0 em todos; head rc=1 em todos, sem traceback
- S8 · review, QA e segurança na volta, confirmados · espera: 3 anexos · obtido: base rc=0 e 0 chamadas; head rc=0 e 3 chamadas
- S9 · 6 pareceres reais (2 commits, 3 papéis), GitHub real, só leitura · espera: confirmado; sha256 trocado, não · obtido: 6 True; 6 False

## Cenários e resultado real
- Sonda própria: `gh` de mentira em pasta vazia criada por ela, `forge-check entrega` como processo, sobre `git archive` da base 49740a7 e do head 347caa3; 7 testes em cada, 0 falhas e 0 erros. Os repositórios temporários vêm do apoio de `tests/test_forge_check_entrega.py` do head.
- S9 chama `confirmado_no_github` do head com o registro local e o parecer lido de `origin/develop`; não roda o `entrega` inteiro sobre um PR real.
- Suíte completa e mutação não rodaram nesta máquina.

Vermelho antes do verde, `bin/forge-testes --vermelho 49740a7dbacce91d6437939074ebe30b5c12a145 --modulos test_forge_check_entrega`:

```
vermelho: base=49740a7dbacc head=347caa3a32ad módulos=test_forge_check_entrega (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_pareceres.py, changelog.d/v052-publicacao-com-status.md
test_github_sem_resposta_segue_fora_e_diz_que_faltou_a_rede · prova (asserção)
test_linha_sem_status_no_github_segue_fora · prova (asserção)
test_reprovado_mais_novo_no_github_segue_fora · prova (asserção)
test_republicado_vale_pela_linha_do_status_mais_novo · prova (asserção)
test_resposta_fora_do_contrato_segue_fora · prova (asserção)
test_status_de_outra_conta_nao_vale_nem_tira_o_da_dona · prova (asserção)
test_status_de_outro_papel_ou_de_outro_commit_segue_fora · prova (asserção)
test_status_verdadeiro_vale_com_uma_leitura_por_parecer · prova (asserção)
contagem: não prova (passa na base)=63; prova (asserção)=8
```

## Mutantes
Saída do CI do PR (jobs 165123734193 e 165123695073). O `rev=` é o commit de merge do PR que o CI testa, não o head.

```
base=49740a7dbacce91d6437939074ebe30b5c12a145 mb=49740a7dbacce91d6437939074ebe30b5c12a145 rev=e1bb72560fc3759e0bb50f6bca8a7f22a93da800
PS1, PS2, PS3, PS4, PS5, PS6, PS8, PS9 · morreu
PS7 · morreu · (erro) o teste declarado deu erro sob o mutante e passa sem ele
EV9, EV10, EV11, EV12, EV13, EV14, EV15, EV16 · morreu
```

`bin/forge-mutante --cobertura --base 49740a7dbacce91d6437939074ebe30b5c12a145`: as 4 linhas de condição mudadas saem `coberta`.

No mutante de `v049-entrega-volta-pareceres-2` que trocou de teste, a recusa sem publicação passa a ter duas camadas; o teste novo guarda a primeira, que evita a chamada de rede.
