---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-piso-do-forge
commit: 085ad8e109d003485e4dadd122caa503611eec17
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-25
---
# QA: v052, PR 1747 (E900.108, parecer da E900.127)

Aprovado. No clone do Forge, com o ruleset e a proteção vazios, a falta do piso não dá mais `fim=verde`. Projeto e plugin de outro nome seguem sem piso. Ficam dois achados baixos, sobre a espera sem mensagem e o texto da skill.

afrouxamento real: não. Comparado com a develop, o conjunto de exigidos só cresce e a única saída nova é `fim=erro`; nenhum teste ou asserção saiu.

- ci: 085ad8e109d003485e4dadd122caa503611eec17 verde

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:221 · Falta um check do piso: o vigia relê sem fim e não imprime nada (reproduzido: 60 leituras, stdout e stderr vazios). Quem usa não sabe o que falta. Diga em stderr, uma vez, os exigidos ausentes.
- A2 (recomendado) skills/esperar-estado/envio-longo.md:47 · A lista de exigidos da skill não cita o piso do clone do Forge nem o `fim=erro` com o git sem resposta. Quem lê a skill não entende por que o vigia espera ou sai 2.

## Critério → teste → resultado
Sem especificação de UX nem contrato: os critérios são os do cartão na E900.108.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: lista vazia não dá verde no clone do Forge | CT-01 `test_piso_do_forge_com_o_ruleset_vazio_segura_o_verde` | cada um dos três ausente, de uma subpasta | passou; falha na base |
| CA-1: o piso é o do `forge-check` | CT-02 `test_piso_do_forge_e_o_do_forge_check` | três nomes | passou; API ausente na base |
| CA-1: dúvida sobre a cópia não vira verde | CT-03 `test_piso_com_o_git_sem_resposta_sai_erro_2` | git ausente | passou; falha na base |
| CA-1: a espera de parecer continua saindo | CT-04 `test_piso_do_forge_nao_segura_o_pr_que_espera_parecer` | rollup sem parecer nem rótulo | passou; falha na base |
| CA-2: fora do Forge nada muda | CT-05 `test_piso_so_vale_no_clone_do_forge` | projeto, outro plugin, fora de repositório | passou; passa na base, como deve |

## Cenários e resultado real
Sondas com o `gh` falso dos testes, em repositórios de brinquedo.

| Cenário | Clone do Forge | Plugin de outro nome | Projeto |
|---|---|---|---|
| Um check do piso nunca aparece | sem fim e sem mensagem (A1) | `fim=verde`, 0 | `fim=verde`, 0 |
| `catraca` vermelha | `fim=vermelho: catraca`, 1 | igual | igual |
| Git fora do PATH | `fim=erro`, 2 (CT-03) | `fim=erro`, 2 | sem manifesto: `fim=verde`, 0 |
| Worktree, piso ausente | espera, como no clone | n/a | n/a |

1. **Quem usa entende a saída e o código?** Sim nas saídas: 0 verde, 1 vermelho com o nome do check, 2 erro com o motivo, 3 espera com os nomes. Não entende na espera sem fim (A1).
2. **Check do piso que nunca aparece:** o vigia espera para sempre e não diz o que falta. A espera sem teto já existe na develop para os exigidos do ruleset; o PR a estende aos destinos sem regra. Os workflows `ci.yml` e `catraca.yml` disparam em `pull_request` sem filtro de branch, então não esperamos o caso no uso normal do Forge; por isso é baixo.
3. **Projeto sem relação com o Forge:** igual. O projeto que é plugin só muda com o git sem resposta, como o corpo do PR declara.
4. **Testes e mutantes:** abaixo.

Confirmo, sem repetir como achado meu, o A1 do parecer de segurança (manifesto ilegível) e o A2 do review (frase do fragmento sobre projetos).

## Vermelho antes do verde
`bin/forge-testes --vermelho f6eebbd41eb9a893c5212433557bd639d24a32cb --modulos test_vigiar_ci`, rc 0:

```
tests.test_vigiar_ci.VigiarCi.test_piso_com_o_git_sem_resposta_sai_erro_2 · H=ok · B=falha · prova (asserção)
tests.test_vigiar_ci.VigiarCi.test_piso_do_forge_com_o_ruleset_vazio_segura_o_verde · H=ok · B=falha · prova (asserção)
tests.test_vigiar_ci.VigiarCi.test_piso_do_forge_e_o_do_forge_check · H=ok · B=erro · prova (API ausente)
tests.test_vigiar_ci.VigiarCi.test_piso_do_forge_nao_segura_o_pr_que_espera_parecer · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=47; prova (API ausente)=1; prova (asserção)=3
```

`tests.test_vigiar_ci` no head: 51 testes, OK.

## Mutantes
A prova é a do CI, no commit revisado: `mutação (specs do diff) (tests/mutantes/v052-vigia-piso-do-forge.json)` terminou em `success`, com os 8 mutantes da spec. Não rodei a mutação na máquina e não li o log mutante a mutante.

`bin/forge-mutante --cobertura --base f6eebbd41eb9a893c5212433557bd639d24a32cb`, rc 0: as linhas 162, 163, 166 e 262 de `bin/forge-vigiar-ci` estão cobertas. Conferi no diff que a soma do piso, a lista dos três nomes e o `except` também têm mutante.

## Não verificado
O vigia contra um PR real com o ruleset vazio.
