---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-d2-sem-pasta-temporaria
commit: 096e49eb50b226ab525b49b539599a68929353c9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, teste do `-d2` sem a pasta temporária (E1.3563, PR 1691)

Mudança só de teste (`tests/test_pre_envio_brief.py`) e um fragmento de changelog.

Afrouxamento real: não. Sai do texto conferido apenas o valor do `TMPDIR`; os três trechos proibidos continuam os mesmos, e a opção `-d2` ou `--d2` emitida pelo gerador ainda reprova.

Limite observado, sem achado: o teste retira qualquer `TMPDIR` não vazio, e o gerador só usa o absoluto. Só um `TMPDIR` relativo e curto esconderia algo, fora do uso real.

- ci: 096e49eb50b226ab525b49b539599a68929353c9 verde

Lido com `gh pr checks 1691` no head: concluídos verdes (suíte 10/10, instalação, catraca, mutação das specs do diff; os de push na develop e cobertura pulados). O único pendente era `bateria (espera parecer)`, que aguarda o parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3563: com pasta `-d2`, cai na base e passa no head | CT-01, CT-02 | nome sorteado da pasta | passou |
| E1.3563: `-d2` ou `--d2` injetado reprova no head | CT-03, CT-04 | opção fora do caminho da pasta | passou |
| E1.3563: afrouxamento real | CT-05 | conferência que não vê nada | não há |

## Cenários e resultado real
À mão, em cópias de `git archive` da base `a0e607458` e do head, só a classe `Gerar`.

- CT-01: base com `TMPDIR` em `forge-partes-d2aeg98i`: 9 testes, 1 falha, `'-d2' unexpectedly found`, em `test_codigo_do_forge_prova_pelo_ci_sem_o_d2_e_fora_do_forge_nao`.
- CT-02: head com a mesma pasta: 10 testes, OK. Head sem `TMPDIR`: 10 testes, OK.
- CT-03: teste novo do head: injeta `-d2` e `--d2` no brief e exige a reprovação; passou.
- CT-04: gerador (`bin/forge-check`, retorno de `provas_do_pq`) alterado para emitir ` -d2` e, depois, ` --d2`: o teste antigo e o novo reprovam nos dois casos, com pasta comum e com pasta `-d2`.
- CT-05: três alterações na conferência, todas pegas pelo teste novo, com as duas pastas: sem a troca da pasta; troca que apaga o texto todo; `-d2` fora da lista proibida.

## Vermelho antes do verde
`bin/forge-testes --vermelho a0e607458c2ba338ab50308c56a39263dfdb5f12 --modulos test_pre_envio_brief` saiu com 1, o esperado aqui: não há implementação a reverter, só o changelog volta à base.

```
vermelho: base=a0e607458c2b head=096e49eb50b2 módulos=test_pre_envio_brief (restrito por --modulos)
revertidos à base: changelog.d/v049-teste-d2-sem-pasta-temporaria.md
mantidos no HEAD: tests/test_pre_envio_brief.py
contagem: não prova (passa na base)=40
nenhum teste prova a mudança.
```

A prova do vermelho deste conserto é a do CT-01 (teste antigo, com a pasta forçada) contra o CT-02.
