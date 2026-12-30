---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-dispensa-igual
commit: c463704544924275daf108840904928ffba31865
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, a dispensa do dia a dia lê o parecer e o uso como as outras ferramentas (E900.1226, PR 2023)

Aprovado, sem achado. Base-sha `d90c6f763d1f48b901024f106dec59d053b38dc2`.

- ci: c463704544924275daf108840904928ffba31865 verde

Lido pelo `gh pr checks 2023`: suíte nas 10 partes, teto de pulados, instalação, verificações longas, conferência da catraca e mutação das 2 specs do diff concluídos e verdes. Pendentes, só os que esperam o parecer ou o rótulo.

afrouxamento real: não. A busca do status é a mesma da base; as conferências novas vêm depois dela e só podem pedir o rótulo. A lista de nomes conferidos no uso só cresce, e a forma indireta conta em chave separada. Na spec `v048-catraca-so-quando-afrouxa-5`, o mutante da parada da busca passa a ser morto por um teste novo, porque a conferência nova cobre o caso do antigo; o teste antigo segue no módulo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Reprovado mais novo num commit anterior, com pasta recusada no meio, pede o rótulo | CT-01, CT-02 | pasta recusada entre o reprovado e o aprovado | passou |
| Casos comuns que já dispensavam continuam dispensando | CT-03, CT-04 | parecer no head, depois dele e no commit de merge | passou |
| Diz se algum controle fica mais fraco | CT-02, CT-05 | dispensa na base contra dispensa no head | passou: não fica |
| Testes e mutantes provam a mudança | CT-06, CT-07 | linha de guarda mudada | passou |

## Cenários e resultado real
- CT-01: o defeito consertado no caminho, reproduzido e conferido primeiro. Em `origem_do_parecer`, o laço é igual ao da base; a conferência dos arquivos roda sobre o status já escolhido, o mais novo.
- CT-02: sonda em repositório temporário com o `gh` falso dos testes, rodando o `tests/catraca.py` da base, do commit `e8a949073d10eb2b96f81d4ee6307f41b3b45c8c` e do head.

| Cenário | base | e8a949073 | head |
|---|---|---|---|
| Reprovado mais novo antes de modelo de ameaça, de aceite ou de modelo `_*` (3 cenários) | pede | dispensa | pede |
| Reprovado mais novo dois commits antes | pede | dispensa | pede |
| Reprovado mais novo antes de pasta recusada já removida | pede | dispensa | pede |
| Reprovado mais novo no commit da pasta recusada | pede | pede | pede |
| Status no head; três pareceres depois; parecer com bug; segunda rodada; reprovado e depois aprovado; parecer modificado; merge como no CI (7 cenários) | dispensa | dispensa | dispensa |
| Modelo de ameaça ou modelo `_*` commitado depois do status (2 cenários) | dispensa | pede | pede |

Em nenhum cenário o head dispensa o que a base pedia. As duas últimas linhas são o aperto que o fragmento de changelog declara.

- CT-03: `python3 -m unittest tests.test_catraca_so_quando_afrouxa` no head: 26 testes, OK.
- CT-04: `python3 -m unittest tests.test_catraca_dispensa_igual` no head: 12 testes, OK.
- CT-05: os outros usos dos símbolos mudados: `DINAMICOS` só entra em `_usos`, e `origem_do_parecer` só em `parecer_publicado_nao_afrouxa`. No CI, o job da catraca roda o script numa worktree inteira da base, com o `bin/forge-check` ao lado.
- CT-06: vermelho antes do verde, por `bin/forge-testes --vermelho d90c6f763d1f48b901024f106dec59d053b38dc2 --modulos test_catraca_dispensa_igual`:

```
vermelho: base=d90c6f763d1f head=c46370454492 módulos=test_catraca_dispensa_igual (restrito por --modulos)
revertidos à base: changelog.d/v052-catraca-dispensa-igual.md, tests/catraca.py
contagem: não prova (passa na base)=6; prova (asserção)=6
```

  Os 6 que passam na base guardam o que não pode mudar (casos que dispensam, pasta que continua fora, texto que não conta) e o reprovado mais novo, que cai no commit intermediário (CT-02).
- CT-07: `bin/forge-mutante --cobertura --base d90c6f763d1f48b901024f106dec59d053b38dc2` lista só linhas cobertas. A rodada dos mutantes é a do CI no mesmo sha: `mutação (specs do diff)` das specs `v052-catraca-dispensa-igual` e `v048-catraca-so-quando-afrouxa-5`, verdes. Não foi repetida à mão.

Acessibilidade e E2E: não se aplicam (sem tela).
