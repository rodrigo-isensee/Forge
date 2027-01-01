---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-mensagem-de-volta
commit: 1e46d0aa3b8b0d53fd6997ae2fa4b0990d5ac795
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-01
---
# QA: PR 2076, causa da recusa do parecer na entrega (v052 E900.1623)

## Rodada fa188ff4

Reprovado por um defeito provado na causa "outra rodada". O veredito da conferência da entrega não muda com o diff.

## Achados da rodada fa188ff4 (fechados em 0418fc92)

- A1 (bloqueante) bin/forge_parecer_de_volta.py:68 · diz "outra rodada" com o código igual: parecer commitado junto de docs/qa/bugs/ ou de achados-recorrentes.md, recusado por `pedido:` errado ou brief sem selo, manda revalidar e a causa real fica (S1, S2, S3).
- A2 (recomendado) bin/forge_parecer_de_volta.py:65 · parecer de devops em docs/devops/ com `tipo: review` recebe "o lugar dele é docs/reviews/"; ali o conserto é o `tipo:`, e mover pode cair sobre o parecer de review (S4).

## Sondas da rodada fa188ff4

- S1 · pedido: errado, parecer e achados-recorrentes no mesmo commit · espera: sem causa de rodada · obtido: "é parecer de outra rodada"
- S2 · pedido: errado, parecer e docs/qa/bugs/ no mesmo commit · espera: sem causa de rodada · obtido: "é parecer de outra rodada"
- S3 · brief do portão sem selo, parecer e bug no mesmo commit · espera: sem causa de rodada · obtido: "é parecer de outra rodada"
- S4 · docs/devops/ com tipo: review · espera: corrigir o tipo: · obtido: "o lugar dele é docs/reviews/"
- S5 · pedido: errado, commit só com o parecer (controle) · espera: recusa sem causa · obtido: recusa sem causa
- S6 · parecer certo e bug no mesmo commit (controle) · espera: rc 0 · obtido: rc 0

## Correção sugerida na rodada fa188ff4 (dono: autor do PR)

A causa "outra rodada" só vale quando o código mudou depois do `commit:` revisado. Commit que traz apenas parecer e anexo do portão não muda o código. Falta o teste desse caso em `tests/test_entrega_mensagem_de_volta.py`.

## Critério → teste → resultado (rodada fa188ff4)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Causa e saída: outra branch | `Causa.test_outra_branch`, `test_outra_branch_tirar_o_arquivo_resolve` | parecer de outra branch; as duas saídas | passou |
| Causa e saída: outro portão | `Causa.test_outro_portao`, S4 | `tipo:` de outra pasta | passou, com A2 |
| Causa e saída: outra rodada | `Causa.test_outra_rodada`, `test_outra_rodada_fora_da_historia`, S1 a S3 | anexo do portão no mesmo commit | falhou (A1) |
| Nenhum brief real passa a ser recusado | regra do selo na base e no head sobre os briefs reais | briefs com etapa de portão | passou |
| Afrouxamento real | `Selo.test_divergentes_segue_recusando`, `test_reescrita_so_em_outra_branch_recusa`, `test_servidor_sem_a_branch_do_parecer_nao_dispensa`, `SemCausa` | veredito da entrega | passou |
| Termos neutros no diff | job `bateria` e suíte do CI; leitura do diff | repositório público | passou |

## Afrouxamento (rodada fa188ff4)

- Conferência da entrega: a linha `causa:` sai com `reprova` falso e só depois de uma recusa; nenhum veredito muda.
- Selo: passa a aceitar um caso a mais, o declarado no PR (local atrasada, servidor que a contém com a `branch:` certa). A conferência da entrega continua sendo a barreira. O rótulo `afrouxa-regra` já está no PR; não foi tocado.

## Cenários e resultado real (rodada fa188ff4)

- Vermelho antes do verde (`bin/forge-testes --vermelho d30ecbb7f213d1448442d1803523fe36f4d0e9de --modulos test_entrega_mensagem_de_volta,test_parecer_de_volta`, como root):

```
vermelho: base=d30ecbb7f213 head=fa188ff4ae72 módulos=test_entrega_mensagem_de_volta,test_parecer_de_volta (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_parecer_de_volta.py, changelog.d/v052-entrega-mensagem-de-volta.md, docs/indice-forge.md
contagem: não prova (passa na base)=21; prova (asserção)=24
```

- Mutantes: a rodada local não executou (`forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado`). Vale a do CI no head do PR, jobs `mutação (specs do diff)` 164401245656 e 164401245667:

```
forge-mutante: pedido=v052-entrega-mensagem-de-volta rev=281b88dadf4e
M1 a M16: morreu
forge-mutante: pedido=v052-entrega-mensagem-de-volta-2 rev=281b88dadf4e
M17, M19 (erro), M20, M21, M22, M23: morreu
```

- As duas specs de `v052-entrega-parecer-de-volta` editadas passaram no CI (jobs 164401245612 e 164401245712); o diff delas só reancora os trechos no código novo.
- `bin/forge-mutante --cobertura --base d30ecbb7f213d1448442d1803523fe36f4d0e9de`: nenhuma condição mudada sem mutante declarado.
- Briefs reais: `recusas_do_selo` da base e do head sobre 35350 arquivos de brief (17222 com etapa de portão), só leitura: 0 recusados a mais e 0 a menos. Mede a regra do selo, não o `forge-check brief` inteiro.
- CI no `commit:`: os jobs do workflow estão verdes (suíte 1/10 a 10/10, instalação, mutação, catraca). Sem a linha `- ci:`, porque o status `parecer-review` do head está vermelho.
- Sondas S1 a S6: repositório de teste descartável, pela mesma base de `tests/test_entrega_mensagem_de_volta.py`.

## Revalidação no head 0418fc92 (delta desde fa188ff4, E900.1623)

Reprovado: A1 e A2 da rodada anterior estão fechados, mas o conserto deixou o CI vermelho por dois motivos no controle (um mutante sobrevivente e uma guarda apagada sem mutante nem isenta). Nenhum defeito de comportamento foi achado nas sondas.

## Achados da rodada 0418fc92 (fechados em 1e46d0aa)

- A3 (bloqueante) bin/forge_parecer_de_volta.py:61 · mutante M1 sobreviveu no CI do head: com o novo `elif` do FORA, `test_parecer_aceito_de_outra_rodada` passa sem `ultima[1]`. Falta o teste do arquivo aceito que ganharia causa (parecer aceito com outra `branch:` ou outro `tipo:`).
- A4 (bloqueante) bin/forge_parecer_de_volta.py:54 · o delta deixou a `catraca (conferência)` vermelha, R-QA: a guarda da base (linha 56), hoje em `pareceres_do_brief`, passou a sair `apagada` (saída 0 em fa188ff4, 1 no head), sem isenta; o rótulo não libera, porque o título não declara R-QA.

## Sondas da rodada 0418fc92

- S1 · pedido: errado, parecer e achados-recorrentes no mesmo commit · espera: sem causa · obtido: sem causa
- S2 · pedido: errado, parecer e docs/qa/bugs/ no mesmo commit · espera: sem causa · obtido: sem causa
- S3 · brief do portão sem selo, parecer e bug no mesmo commit · espera: causa do selo que falta · obtido: "não tem brief selado do portão"
- S4 · docs/devops/ com tipo: review · espera: corrigir o tipo: · obtido: "peça ao portão que grave tipo: revisao-devops"
- S5 · pedido: errado, commit só com o parecer (controle) · espera: recusa sem causa · obtido: recusa sem causa
- S6 · parecer de qa certo e bug no mesmo commit (controle) · espera: rc 0 · obtido: rc 0
- S7 · reprovado sem selo, depois o selo indicado na causa · espera: causa do selo e então rc 0 · obtido: igual ao esperado
- S8 · commit: abreviado com o código selado, depois o sha completo · espera: recusa e então rc 0 · obtido: igual ao esperado

## Correção sugerida na rodada 0418fc92 (dono: autor do PR)

- A3: um teste em que a conferência aceita o arquivo e o parecer tem outra `branch:`, sem nenhuma linha `causa:`, e apontar M1 para ele. Se não houver caminho que aceite tal arquivo, declarar M1 como equivalente, com a justificativa.
- A4: declarar em `isentas` da spec do diff a condição movida (coberta por M18 e M29 de `v052-entrega-parecer-de-volta-2.json`), ou dar a ela mutante que a checagem case.

## Critério → teste → resultado (rodada 0418fc92)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: sem causa de rodada com o código igual | `test_registro_de_bug_no_commit_do_parecer_nao_e_rodada`, `test_veredito_invalido_ou_outro_pedido`, S1 a S3, S5 | anexo do portão no mesmo commit | passou |
| A2: devops com `tipo: review` | `test_devops_com_tipo_review_conserta_o_tipo`, S4 | `tipo:` trocado | passou |
| Causa e saída: selo e outra rodada | `test_sem_brief_selado_o_selo_resolve`, `test_outra_rodada`, S7, S8 | commit sem selo, abreviado, mais antigo que o selado | passou |
| Cada guarda mudada tem mutante que morre | specs do diff no CI; `--cobertura` | controle do diff | falhou (A3, A4) |
| Termos neutros no diff | jobs da suíte e da bateria (passos); leitura do diff | repositório público | passou |

## Afrouxamento (rodada 0418fc92)

- afrouxamento real: não. A linha `causa:` sai com `reprova` falso, depois de uma recusa; o veredito da entrega não muda, e a regra do selo do brief não mudou neste delta.
- A guarda que a catraca dá como apagada está em `pareceres_do_brief`, com os mutantes M18 e M29 mortos no CI: é falta de declaração, não controle mais fraco.

## Cenários e resultado real (rodada 0418fc92)

- Vermelho antes do verde (`bin/forge-testes --vermelho fa188ff4ae72f63a9a4998ce9128d3137cb2f1c0 --modulos test_entrega_mensagem_de_volta,test_parecer_de_volta`, como root), saída 0:

```
vermelho: base=fa188ff4ae72 head=0418fc920f8a módulos=test_entrega_mensagem_de_volta,test_parecer_de_volta (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_parecer_de_volta.py, changelog.d/v052-entrega-mensagem-de-volta.md
contagem: não prova (passa na base)=42; prova (asserção)=12
```

- Mutantes, pelo CI no head (jobs 164574622000 e 164574621908):

```
forge-mutante: pedido=v052-entrega-mensagem-de-volta rev=472cb0bea184
M1 · sobreviveu; M2 a M16: morreu
forge-mutante: pedido=v052-entrega-mensagem-de-volta-2 rev=472cb0bea184
M17, M19 (erro), M20 a M32: morreu
```

- As specs `v052-entrega-parecer-de-volta` passaram no CI.
- `bin/forge-mutante --cobertura --base d30ecbb7f213d1448442d1803523fe36f4d0e9de`: saída 0 em fa188ff4 e saída 1 em 0418fc92, com `apagada · bin/forge_parecer_de_volta.py:56(base)`.
- CI no `commit:`: suíte 1/10 a 10/10, instalação e verificações longas verdes; vermelhos `mutação (specs do diff)`, `catraca (conferência)`, `catraca`, `bateria` e o status `parecer-review`. Sem a linha `- ci:`.
- Sondas S1 a S8: repositório de teste descartável, pela mesma base de `tests/test_entrega_mensagem_de_volta.py`.

## Revalidação no head 1e46d0aa (delta desde 0418fc92, E900.1623)

Aprovado: A3 e A4 estão fechados e o delta não traz defeito novo. O delta é um commit só, com um teste e uma isenta; `bin/` não mudou.

- A3: fechado. O teste `SemCausa.test_parecer_de_outra_branch_aceito_pelo_declarado` cobre o arquivo aceito que ganharia causa, e M1 aponta para ele.
- A4: fechado. A condição movida está em `isentas`, e a `catraca (conferência)` do head está verde.

## Critério → teste → resultado (revalidação 1e46d0aa)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A3: arquivo aceito não ganha causa | `test_parecer_de_outra_branch_aceito_pelo_declarado`, M1 | parecer de outra branch aceito pelo declarado | passou |
| A4: toda condição mudada ou movida está declarada | `--cobertura`; M18 e M29 no CI | raiz da pasta de parecer e modelo | passou |
| Cada guarda mudada tem mutante que morre | quatro specs do diff no CI | controle do diff | passou |
| Termos neutros no delta | leitura do diff; suíte e bateria do CI | repositório público | passou |

## Afrouxamento (revalidação 1e46d0aa)

- afrouxamento real: não. O comportamento não muda neste delta. A isenta cobre um trecho exato de um arquivo, de uma condição que segue no código (`pareceres_do_brief`, sem o `not`) e tem M18 e M29 mortos.
- A `catraca (conferência)` avisa valor esperado trocado em `SeloLigado.test_parecer_de_outra_branch_nao_sela`: o texto esperado ficou mais específico, e o código de saída e o veredito conferidos pelo teste são os mesmos.
- O check `catraca` segue à espera do rótulo do dono; não foi tocado.

## Cenários e resultado real (revalidação 1e46d0aa)

- `python3 -m unittest tests.test_entrega_mensagem_de_volta` numa cópia do head: `Ran 22 tests`, `OK`, nenhum pulado.
- O defeito de volta, numa cópia descartável (linha 61 sem `ultima[1]`): o teste novo falha com `AssertionError: 'causa:' unexpectedly found`. É a prova de vermelho deste teste; contra a base sem a funcionalidade ele passaria, porque não há linha `causa:`.
- `python3 bin/forge-mutante --cobertura --base d30ecbb7f213d1448442d1803523fe36f4d0e9de`: saída 0, com `isenta · bin/forge_parecer_de_volta.py:56(base)`.
- Mutantes, pelo CI no head (jobs 164590667053, 164590667068, 164590667056 e 164590667011):

```
forge-mutante: pedido=v052-entrega-mensagem-de-volta rev=c0b666088a8b
M1 a M16: morreu
forge-mutante: pedido=v052-entrega-mensagem-de-volta-2 rev=c0b666088a8b
M17, M19 (erro), M20 a M32: morreu
forge-mutante: pedido=v052-entrega-parecer-de-volta rev=c0b666088a8b
M1 a M16: morreu
forge-mutante: pedido=v052-entrega-parecer-de-volta-2 rev=c0b666088a8b
M17, M18, M19, M20 (erro), M21 a M30: morreu
```

- ci: 1e46d0aa3b8b0d53fd6997ae2fa4b0990d5ac795 verde
