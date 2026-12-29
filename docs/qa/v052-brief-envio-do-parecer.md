---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-brief-envio-do-parecer
commit: 769596dc86562e9b46810386c87d9ab2bc7e5d98
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, linha de envio do parecer no brief (PR 1951, E900.779)

- ci: 769596dc86562e9b46810386c87d9ab2bc7e5d98 verde

Estado lido por `gh pr checks 1951` no head: suíte (10 partes), mutação (specs do diff), catraca (conferência), instalação e passos com `pass`; pendentes só os que esperam o parecer e o rótulo.

afrouxamento real: nenhum. O diff muda o texto de duas linhas do brief e o argumento que as formata; nenhuma conferência, hook ou passo de CI muda. A asserção do `git pull --rebase` ficou mais estrita e o teste de tamanho passou a cobrir QA e segurança.

## Teste de negócio
A1: sim; atinge o brief de cada portão com a branch no repositório de controle. Vira cartão (`R-QA`).

## Achados
- A1 (recomendado) bin/forge-check:12712 · o brief de portão segue gerando `PQ-N (push)` (remoto igual ao head local), e a linha de envio agora manda parar no commit, sem push. Ensaio: parado no commit, remoto e local diferem. Contorno: quem escreve o brief apaga o PQ.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linha diz os passos da skill, na ordem (review, QA, segurança) | `test_passos_na_ordem_da_skill` | tipo de cada portão | passou |
| Comandos são os da skill | `test_comandos_sao_os_da_skill` | skill muda, brief acompanha | passou |
| Código em repositório de fora não manda publicar | `test_nao_manda_publicar_e_diz_o_motivo` | sem PR da branch | passou |
| Brief não estoura o teto | `tests/test_brief_tamanho.py` | 600 etapas | passou |
| Linha clara para quem a recebe | ensaio abaixo | junção recusada, atrás do remoto | passou, com A1 no resto do brief |

## Cenários e resultado real
Briefs gerados pelo `forge-check brief gerar` do head numa pasta de controle descartável (projeto que não é o Forge): review, QA e segurança, cada um com o código dentro e fora do repositório de controle. A linha de envio sai uma vez em cada um dos seis, com o `tipo:` certo no caminho da cópia, e não se contradiz.

Ensaio da linha ao pé da letra, com `gh` falso e destino de envio num repositório nu local (nada publicado de verdade). A autoria foi gravada pelo `hooks/conformidade.py` chamado como PostToolUse; `forge-check`, `forge-enviar-pareceres` e o git rodaram de verdade.

| CT | Cenário | Resultado |
|---|---|---|
| CT-01 | três portões: cópia, publicar, commit só do parecer, parar; depois a junção | publicou os três; `fim=ok pareceres=3 envios=1` |
| CT-02 | commit com o registro de achados recorrentes | junção recusou (não toca só o documento do papel); o push do revisor passou |
| CT-03 | segundo revisor atrás do remoto | push recusado; `git pull --rebase origin <branch>` e o push passaram |
| CT-04 | código fora: `git worktree add` da linha da cópia | criou a branch do parecer no Revisar-sha |
| CT-05 | parado no commit, conferir o `PQ-N (push)` gerado | remoto diferente do head local (A1) |

Não ensaiado: a publicação e a junção contra o GitHub real nos portões que não são o meu; o `forge-check pr --previo` dentro do projeto descartável.

## Testes do repositório
- `python3 -m unittest tests.test_brief_envio_do_parecer tests.test_repo_codigo_brief tests.test_brief_tamanho`: `Ran 44 tests` `OK`.
- `tests/test_trilha_forge_check.py`, também no diff, não rodou à mão (brief); a suíte do CI no head passou.
- Mutantes: não rodados à mão (brief); check `mutação (specs do diff) (tests/mutantes/v052-brief-envio-do-parecer.json)` com `pass` no head. `forge-mutante --cobertura --base ec310651ee0971145502711511a7781c49158944` não listou condição sem mutante.

```
vermelho: base=ec310651ee09 head=769596dc8656 módulos=test_brief_envio_do_parecer (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-brief-envio-do-parecer.md
mantidos no HEAD: tests/mutantes/v052-brief-envio-do-parecer.json, tests/test_brief_envio_do_parecer.py, tests/test_brief_tamanho.py, tests/test_trilha_forge_check.py
tests.test_brief_envio_do_parecer.EnvioComOCodigoFora.test_nao_manda_publicar_e_diz_o_motivo · H=ok · B=falha · prova (asserção)
tests.test_brief_envio_do_parecer.EnvioComoNaSkill.test_comandos_sao_os_da_skill · H=ok · B=falha · prova (asserção)
tests.test_brief_envio_do_parecer.EnvioComoNaSkill.test_passos_na_ordem_da_skill · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=3
```
