---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-textos-contam-cartoes
commit: 19033834fe5ccdb94b47001b9d922c3e6d6c7842
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, a versão fecha com 20 cartões entregues (E900.1193, PR 2020)

Aprovado, sem achado. Base-sha `6cfa03ff01fefebadf907e0fa4762364c83f52ce`, igual à `origin/develop` na hora da revisão. O diff tem texto, teste, invariantes, fixture, spec de mutação e fragmento.

- ci: 19033834fe5ccdb94b47001b9d922c3e6d6c7842 verde

Lido pelo `gh pr checks 2020`: suíte nas 10 partes, teto de pulados, instalação, conferência da catraca e mutação das specs do diff concluídos e verdes. Fora deles, só os que esperam o parecer ou o rótulo.

afrouxamento real: não. Os 4 invariantes trocados em `tests/config.json` seguem nos mesmos arquivos, com o mesmo número (20), a mesma recusa de versão por dia e os mesmos IDs de regra. Muda a unidade, de item para cartão entregue, que é a que o contador com quadro e o corte já usam. A catraca pede o rótulo pela troca literal dos textos.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os textos trocados não se contradizem entre si nem com o contador | CT-01, CT-02 | versão por PR ou item contra cartão em Pronto | passou |
| O teste novo falha com o texto antigo em cada lugar | CT-03, CT-04 | cada linha trocada, sozinha | passou |
| Diz se algum controle fica mais fraco | CT-05 | número, força e regra dos invariantes | passou: não fica |

## Cenários e resultado real
- CT-01: diff dos 7 textos lido linha a linha. Todos dizem 20 cartões entregues; `ritmo-e-corte.md` e `fechamento-integrador.md` dizem cartões em Pronto, como o passo V4 do `forge-fechar --corte`, que chama o contador com `--quadro`.
- CT-02: busca por "20 itens", "itens integrados" e variantes em agentes, skills, modelos, regras, README e no fechamento do integrador: não sobra texto de fechamento de versão com a unidade antiga.
- CT-03: `python3 -m unittest tests.test_contador_conta_cartoes` no head: 16 testes, OK. Vermelho antes do verde:

```
vermelho: base=6cfa03ff01fe head=19033834fe5c módulos=test_contador_conta_cartoes (restrito por --modulos)
revertidos à base: agents/jarvis.md, agents/tech-lead.md, changelog.d/v052-textos-contam-cartoes.md, docs/fechamento-integrador.md, skills/falar-com-o-dono/nao-trava.md, skills/fluxo-do-pedido/SKILL.md, skills/trabalho-em-paralelo/ritmo-e-corte.md, templates/projeto/CLAUDE.md
mantidos no HEAD: tests/config.json, tests/fixtures/diretrizes-do-dono.json, tests/mutantes/v052-textos-contam-cartoes.json, tests/test_contador_conta_cartoes.py
tests.test_contador_conta_cartoes.TextosContamCartoes.test_cada_texto_do_fechamento_diz_20_cartoes_entregues · H=ok · B=falha · prova (asserção)
tests.test_contador_conta_cartoes.TextosContamCartoes.test_nenhum_texto_do_time_fecha_a_versao_por_itens · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=14; prova (asserção)=2
```

Os 14 que passam na base são os testes do contador, que este diff não muda.

- CT-04: sonda em cópia descartável, voltando ao texto antigo uma linha por vez e rodando os 2 testes de texto. As 9 linhas derrubam a rodada:

| Linha voltada | Testes que falham |
|---|---|
| `agents/jarvis.md:37` | os 2 |
| `agents/tech-lead.md:44` | os 2 |
| `templates/projeto/CLAUDE.md:15` | os 2 |
| `docs/fechamento-integrador.md:109` | os 2 |
| `skills/falar-com-o-dono/nao-trava.md:19` | os 2 |
| `skills/fluxo-do-pedido/SKILL.md:45` | os 2 |
| `skills/trabalho-em-paralelo/ritmo-e-corte.md:8` | o que proíbe o texto antigo |
| `skills/trabalho-em-paralelo/ritmo-e-corte.md:56` | o que proíbe o texto antigo |
| `skills/trabalho-em-paralelo/ritmo-e-corte.md:57` | o que proíbe o texto antigo |

- CT-05: invariantes, motivos e trechos das diretrizes 21 e 34 comparados antes e depois. Nenhum sai sem substituto. Mutação: não rodada localmente por ordem do brief (máquina carregada); o job das specs do diff passou no CI.

## Fora do diff, sem achado
- Os comentários de `bin/forge-fechar` (linhas 132 e 141) ainda dizem 20 itens; o corpo do PR os deixa de fora, e o código deles conta cartões.
- Nesta base, o `forge-check status` chama o contador sem quadro. A troca disso é outra etapa do pedido (E900.1163), em outro PR.
