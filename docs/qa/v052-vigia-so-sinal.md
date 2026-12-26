---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-so-sinal
commit: 00e5d456cbc24d7462a3d835c0101e20eecb520c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, E900.203 (PR 1762)

Aprovado. O PR que só tem os status de espera agora sai com `fim=erro` e 2 na 20.ª leitura; na base ele seguia esperando. Com check do CI ao lado, nada mudou. Um achado recomendado, sobre o texto da mensagem.

- ci: 00e5d456cbc24d7462a3d835c0101e20eecb520c verde

## Achados

- A1 (recomendado) bin/forge-vigiar-ci:283 · A linha do erro não diz o que fazer, e com só os status de espera na tela "nenhum check" confunde. Dizer que o CI não nasceu e o próximo passo (conferir o envio no PR e lançar o vigia de novo).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só os status de espera: `fim=erro` e 2 | `test_so_o_sinal_de_espera_ate_o_teto_sai_erro_2` e sonda | cada status, os dois, sinal entre vazias; 20.ª leitura | passou |
| Nenhum check: `fim=erro` e 2 | `test_lista_de_checks_vazia_ate_o_teto_sai_erro_2` e sonda | lista vazia e ausente | passou |
| Status de espera com check pendente segue esperando | `test_sinal_de_espera_com_check_pendente_segue_sem_teto` e sonda | 25 leituras, acima do teto | passou |
| Status de espera com check verde | sonda | exigidos presentes (0) e exigido ausente além do teto | passou |
| Status de espera com check vermelho | sonda | 1.ª leitura | passou |
| Check de verdade no meio zera a conta | sonda | 19 leituras de cada lado; pendente, status externo e verde | passou |

## Perguntas do brief
1. **Cada caso sai com o código e o texto certos?** Sim, na tabela abaixo.
2. **A conta zera com um check de verdade no meio?** Sim. Com 19 leituras só de sinal, um check pendente, outras 19 e o verde, sai 0 na 40.ª. Se depois do check voltam só os sinais, a contagem recomeça e o erro sai 20 leituras depois.
3. **A mensagem diz a quem não programa o que fazer?** Não. Diz o que aconteceu, sem o próximo passo (A1). O texto não mudou neste diff. O guia `skills/esperar-estado/envio-longo.md` segue sem citar a saída, como já apontado no parecer `docs/qa/v052-vigia-rollup-vazio.md`.
4. **Cada guarda do diff tem mutante declarado?** Sim. O diff de código muda uma linha, `bin/forge-vigiar-ci:281`. A spec `tests/mutantes/v052-vigia-so-sinal.json` cobre o descarte do status de espera, o zerar só por check do CI e o check pendente ao lado do sinal. O zerar e o somar da conta seguem na spec `tests/mutantes/v052-vigia-rollup-vazio.json`, atualizada para o texto novo sem trocar guarda nem teste. A leitura de `name` ou `context` é exercida pelos casos de sinal e de check acima.

**afrouxamento real: não.** Comparado com a develop, só muda o caso que esperava sem fim, e a saída nova é erro. Nenhum check, exigido, recusa ou asserção sai.

## Cenários e resultado real
Sonda com o `gh` falso dos testes, a ferramenta da base contra a do head. "Esperando" é sem saída em 20 s.

| Caso | Base | Head |
|---|---|---|
| Só status de espera | esperando | `fim=erro: nenhum check depois de 20 leituras`, 2, na 20.ª |
| Nenhum check | `fim=erro`, 2, na 20.ª | igual |
| Sinal e pendente 25 vezes, depois verde | 0, na 26.ª | igual |
| Sinal e verde, exigidos presentes | 0, na 1.ª | igual |
| Sinal e verde, exigido ausente 25 vezes | 0, na 26.ª | igual |
| Sinal e vermelho | `fim=vermelho: testes`, 1 | igual |
| 19 sinais, pendente, 19 sinais, verde | 0, na 40.ª | igual |
| 19 sinais, status externo, 19 vazias, verde | 0, na 40.ª | igual |
| 19 sinais, verde sem exigido, sinais até o fim | esperando | 2, na 40.ª |

- Vermelho (`bin/forge-testes --vermelho 6f4aec9951e982d312a8a2ec26bcead26eb21f50 --modulos test_vigiar_ci`), saída 0 (das linhas por teste, só a que prova):

```
vermelho: base=6f4aec9951e9 head=7912158acebf módulos=test_vigiar_ci (restrito por --modulos)
revertidos à base: bin/forge-vigiar-ci, changelog.d/v052-vigia-so-sinal.md, docs/security/v052-vigia-so-sinal.md
mantidos no HEAD: tests/mutantes/v052-vigia-rollup-vazio.json, tests/mutantes/v052-vigia-so-sinal.json, tests/test_vigiar_ci.py
tests.test_vigiar_ci.VigiarCi.test_so_o_sinal_de_espera_ate_o_teto_sai_erro_2 · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=57; prova (asserção)=1
```

- Os 58 testes de `tests.test_vigiar_ci` passaram no head (coluna H da rodada acima).
- Cobertura (`bin/forge-mutante --cobertura --base 6f4aec9951e982d312a8a2ec26bcead26eb21f50`): a linha 281 sai `coberta`; nenhuma condição mudada sem mutante declarado.
- CI do commit revisado, check-runs de `00e5d456c` lidos pela API: todos `success` ou `skipped`, inclusive a suíte, a catraca e os dois jobs de mutação das specs do diff. A mutação não foi rodada aqui.
- Acessibilidade e E2E: `n/a`, comando de terminal sem tela.
