---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-guia-ci-longo
commit: c045c919d070575858e8681d986a623823caf1ed
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, CI longo da skill esperar-estado (E900.319, PR 1782)

- ci: c045c919d070575858e8681d986a623823caf1ed verde
  Rodada 51856151463: concluída com `success`; a suíte em 10 partes, `bateria (python 3.14)`, `catraca` e `mutação (specs do diff)` passaram.

Afrouxamento real: não. Na develop, a regra 6 mandava um laço sem teto. No head, manda o `forge-vigiar-ci`, que tem teto quando o CI não nasce e confere os checks exigidos. A frase do subagente não muda. Os trechos encurtados mantêm a obrigação: "sem encerrar o turno" virou ponteiro para a regra 4, e o "no mesmo turno" continua na própria seção.

## Achados
- A1 (recomendado) skills/esperar-estado/SKILL.md:16 · no `fim=erro` sem check, a regra manda olhar a lista de rodadas e relançar, sem pedir correção antes nem dizer quando relatar: CI que não nasce pode repetir a espera sem fim. O `envio-longo.md` já diz "corrija e lance de novo".
- A2 (recomendado) skills/briefs-e-conferencia/autor-ate-o-merge.md:7 · ainda manda seguir "no laço sem teto da regra 6", que a regra deixou de ter. Arquivo fora do diff; o corpo do PR declara.

## Critério → teste → resultado
Os critérios são as perguntas do brief.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CI longo: chega ao fim | CT-01 | pendente por muitas leituras | passou |
| Teto | CT-02, CT-03 | 20.ª leitura sem check; 5 voltas do laço | passou, com A1 |
| Erro | CT-04 | `gh` que não lê o PR | passou |
| Comandos rodam como escritos | CT-03, CT-05, CT-06 | n/a | passou |
| Mutantes cobrem as frases novas | CT-07 | frase nova da regra 6 | passou |
| Teste novo prova a correção | CT-08 | base contra head | passou |

## Cenários e resultado real
- **CT-01** (`gh` falso, `bin/forge-vigiar-ci` do head, `--intervalo 0`): PR com o exigido em andamento por 39 leituras e depois verde: `fim=verde`, rc=0, 40 leituras. O teto de 20 não corta CI pendente.
- **CT-02** (`gh` falso): PR sem check: `fim=erro: nenhum check depois de 20 leituras`, rc=2, 20 leituras. A linha é a mesma que a regra 6 cita.
- **CT-03** (laço do PR, como escrito, num PR aberto de verdade com check pendente): `fim=teto`, código 1.
- **CT-04** (`gh` falso): `fim=erro: o gh não leu o PR 3`, rc=2. A tabela da skill manda relatar.
- **CT-05**: `forge-vigiar-ci 1777` (PR mesclado, do PATH): `fim=MERGED`, rc=0. O `gh run list --branch <branch>` da linha `fim=sem-ci`, com a branch deste PR, listou as rodadas.
- **CT-06**: o envio longo e o laço do log, com caminho literal: `fim=rc=0`.
- **CT-07**: os três mutantes declarados cobrem o que a regra 6 ganhou: o comando do vigia, a frase do CI que não nasceu com o passo seguinte, e o número 20. A rodada deles é a do CI (check `mutação (specs do diff)`, `success`); não rodaram à mão, por ordem do acionamento. As outras frases mudadas são só encurtamento, sem obrigação nova. Pedido de texto, sem linha de guarda em código.
- **CT-08**: `bin/forge-testes --vermelho b1176a7f22579c7e301151220ad962e7377037e6 --modulos test_esperar_estado_ci_longo`:

```
vermelho: base=b1176a7f2257 head=e31efd0909ee módulos=test_esperar_estado_ci_longo (restrito por --modulos)
revertidos à base: changelog.d/v052-esperar-guia-ci-longo.md, docs/reviews/v052-esperar-guia-ci-longo.md, skills/esperar-estado/SKILL.md
mantidos no HEAD: tests/mutantes/v052-esperar-guia-ci-longo.json, tests/test_esperar_estado_ci_longo.py
tests.test_esperar_estado_ci_longo.RegraDoCiLongo.test_nenhuma_regra_manda_laco_sem_teto · H=ok · B=falha · prova (asserção)
tests.test_esperar_estado_ci_longo.RegraDoCiLongo.test_regra_diz_a_saida_sem_check_e_o_passo_seguinte · H=ok · B=falha · prova (asserção)
tests.test_esperar_estado_ci_longo.RegraDoCiLongo.test_regra_manda_o_vigia_em_segundo_plano · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=3
```

O head `e31efd090` só acrescenta um parecer ao código de `c045c919d`.

- **Módulos alcançados pelo diff** (`test_esperar_estado_ci_longo`, `test_esperar_estado`, `test_vigia_guia`, `test_pq_sem_variavel_skills`, `test_comandos_gh_dica`, `test_comando_pronto`): 53 testes, `OK`.
- **`forge-check docs --base develop`** (antes deste arquivo): `docs: ok`.
