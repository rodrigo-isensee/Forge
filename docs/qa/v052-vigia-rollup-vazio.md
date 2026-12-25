---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-rollup-vazio
commit: 5145eeaa503355dcaf0ed212984b70d703289625
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052, PR 1754 (E900.143, parecer da E900.156)

- ci: 5145eeaa503355dcaf0ed212984b70d703289625 verde

## Achados

- A1 (recomendado) skills/esperar-estado/envio-longo.md:46 · O guia ainda diz "sem teto" e que rollup vazio é pendente, e as causas de `fim=erro` (linhas 54 e 55) não citam o PR sem check. Quem recebe a saída nova não acha o que fazer: diga o teto de 20 leituras e o próximo passo.

## Critério → teste → resultado
Os critérios são os do item E900.143 do pedido e os pontos do acionamento. Os testes são de `tests/test_vigiar_ci.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| PR sem check nenhum devolve o controle com `fim=erro` e 2 | `test_lista_de_checks_vazia_ate_o_teto_sai_erro_2` | lista vazia, ausente e sem item que seja check; 20.ª leitura | passou |
| Check que nasce antes do teto segue até o verde | `test_check_antes_do_teto_segue_ate_o_verde` | 19 leituras vazias | passou |
| Um check qualquer zera a conta | `test_um_check_qualquer_zera_a_conta_das_vazias` | pendente e não exigido, 19 vazias de cada lado | passou |
| Exigido ausente com outro check segue sem teto | `test_exigido_ausente_com_outro_check_segue_sem_teto` | 25 leituras, acima do teto | passou |
| Conflito e PR fechado ou mesclado seguem como antes | `test_conflito_ou_pr_fechado_depois_de_vazias_sai_como_antes` | os três na 20.ª leitura | passou |
| Check pendente segue como antes | sonda da base contra o head | 200 leituras | passou |

## As quatro perguntas
1. **PR sem check devolve o controle, com mensagem clara?** Sim: `fim=erro: nenhum check depois de 20 leituras`, código 2. A linha diz o que aconteceu. O que fazer em seguida não está na linha nem no guia (A1).
2. **Sem check e depois verde sai 0, e a conta zera?** Sim. Cinco leituras vazias e verde saem 0 na 6.ª. Com 19 vazias, um pendente, 19 vazias e verde, sai 0 na 40.ª.
3. **Pendente, conflito e PR fechado seguem como antes?** Sim. Base e head dão a mesma saída e o mesmo número de leituras.
4. **Os testes novos falham sem o código?** Um dos cinco falha na base: o do teto. Os outros quatro passam na base por natureza, porque guardam o que não podia mudar; a prova deles é a mutação, em que cada um derruba a sua troca.

**CI que demora a abrir é dado por perdido cedo demais?** Não vejo esse risco no intervalo padrão. São 570 s de espera entre as 20 leituras, mais o tempo das chamadas ao `gh`. Job na fila já aparece como check, então fila de runner não conta. Se a rodada demorar mais que isso para ser criada, a saída é erro, nunca verde, e basta lançar o vigia de novo. Com `--intervalo` menor o prazo encolhe na mesma proporção; nenhum texto do repositório manda usar um.

**afrouxamento real: não.** Comparado com a develop, só muda o caso que esperava sem fim, e a saída nova é erro. Nenhum check, exigido, recusa ou asserção sai.

## Cenários e resultado real
- `python3 -m unittest tests.test_vigiar_ci`: 56 testes, `OK`.
- Vermelho (`bin/forge-testes --vermelho 976351fa0a14277a0733fe2989931b7c0443991b --modulos test_vigiar_ci`), saída 0:

```
vermelho: base=976351fa0a14 head=af6e25460cd8 módulos=test_vigiar_ci (restrito por --modulos)
revertidos à base: bin/forge-vigiar-ci, changelog.d/v052-vigia-rollup-vazio.md, docs/reviews/v052-vigia-rollup-vazio.md, docs/security/v052-vigia-rollup-vazio.md
mantidos no HEAD: tests/mutantes/v052-vigia-rollup-vazio.json, tests/test_vigiar_ci.py
tests.test_vigiar_ci.VigiarCi.test_lista_de_checks_vazia_ate_o_teto_sai_erro_2 · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=55; prova (asserção)=1
```

- Mutação (`bin/forge-mutante tests/mutantes/v052-vigia-rollup-vazio.json`): as 7 trocas da lista morreram, nas linhas 208, 279, 280, 281 e 282 de `bin/forge-vigiar-ci`. O semáforo da máquina não grava no sandbox e a ferramenta seguiu por haver folga.
- Cobertura (`--cobertura --base 976351fa0a14277a0733fe2989931b7c0443991b`): as linhas 279, 280 e 281 saem `coberta`; nenhuma condição mudada sem troca declarada.
- Sonda de brinquedo, com o `main()` da base e o do head, `gh` e relógio simulados:

| Caso | Base | Head |
|---|---|---|
| Sem check (também com `--exige` ou `mergeable` UNKNOWN) | ainda esperando em 200 leituras | `fim=erro`, 2, na 20.ª, 570 s |
| Check pendente sempre | esperando | esperando |
| Conflito e PR fechado | 1, na 1.ª | 1, na 1.ª |
| `gh` falha na 15.ª leitura vazia | `fim=erro`, 2 | igual |

- CI do commit revisado: check-runs de `5145eeaa5` lidos pela API, todos `success` ou `skipped`, com a bateria, a catraca e a mutação das specs do diff.
- Acessibilidade e E2E: `n/a`, comando de terminal sem tela.
