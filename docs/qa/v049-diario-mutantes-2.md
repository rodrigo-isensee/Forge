---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-2
commit: 289a25fba185a1a5eced06d1874fbb70edfed713
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, segundo conserto da conferência diária de mutantes (PR 1717)

- ci: 289a25fba185a1a5eced06d1874fbb70edfed713 verde

Lido em `gh api repos/.../commits/289a25f.../check-runs`: suíte 10 de 10, instalação, teto de pulados, catraca e a mutação das quatro specs mudadas com `success`; só ficam os `skipped` próprios de push na develop.

afrouxamento real: não. O diff não toca código de produção, `tests/config.json` nem a catraca. As specs passam a citar testes que matam os mutantes (os módulos antigos das duas guardas de `desatualiza` deixavam o mutante vivo, ver abaixo) e o teste da ação ganha uma asserção.

## Achados
- A1 (recomendado) tests/mutantes/pn6-base-recusada.json:8 · a descrição fala em base do dono e em `gerar` recusar o que o `entrega` aceita; o teste citado agora cobre só o `entrega` sem `conferida`. A mesma frase está em tests/mutantes/placar.json:37.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Guarda de `desatualiza` no conflito (bin/forge-check:861) cai com o teste citado | `test_conflito_no_changelog_resolvido_com_linha_nova_invalida` | linha nova na resolução do conflito | passou: morre no CI e passa sem o mutante |
| Guarda de `desatualiza` sem base (bin/forge-check:1035) cai com o teste citado | `test_sem_base_continua_estrito` | sem base | passou: morre no CI e passa sem o mutante |
| Contagem e limiar da ação da reprovação (bin/forge-check:7386 e :7389) | `..._vai_ao_jarvis_pela_recomendacao` | limiar e classe diferente | passou: os quatro morrem no CI |
| Base-sha como Desde (bin/forge-check:3323), nas specs do placar e da base recusada | `DesdeNoBaseSha.test_sem_conferida_o_base_sha_vale_como_a_branch_inteira` | branch sem `conferida` | passou: morre no CI |

## Cenários e resultado real

### Cair com `TypeError` basta como prova? Sim
Rodei os dois testes com o mutante aplicado numa cópia descartável do head (`git archive`):

```
== guarda :861, test_conflito_no_changelog_resolvido_com_linha_nova_invalida rc=1
    if member not in container:
TypeError: argument of type 'NoneType' is not a container or iterable
== guarda :1035, test_sem_base_continua_estrito rc=1
    if member not in container:
TypeError: argument of type 'NoneType' is not a container or iterable
```

O erro sai no `assertIn`, e o `None` é o valor com que `commit_vale` diz "o parecer vale" (bin/forge-check:1044-1045). É exatamente a falha que o teste guarda: o parecer desatualizado passa por válido. Sem o mutante os testes passam, e o `forge-mutante` conta o erro com controle verde como morte. Conferir antes que veio um texto só melhoraria a mensagem; não é exigido.

### A asserção nova da ação da reprovação cai pelo motivo certo
Mutante que conta todas as classes no limiar:

```
com o teste do head:  AssertionError: 'reprovou' unexpectedly found in 'ação: jarvis: escopo reprovou 4 vezes o brief ...'  (7 testes, 1 falha)
com o teste da base:  Ran 7 tests ... OK  (mutante sobrevive)
```

### Os testes antigos não provavam
Com cada uma das duas guardas de `desatualiza` mutada, `tests.test_qa_lote_l08` e `tests.test_sobreposicao_quadro` rodam 130 testes e dão OK (o mutante sobrevive).

### Testes citados sem mutante
`tests.test_acao_da_reprovacao`, `tests.test_portao_diff_proprio` e `DesdeNoBaseSha` (31 testes): OK.

### Mutação (log dos jobs do CI, merge de `76d321e76` em `29987a374`)
`76d321e76` difere do `commit:` só em `docs/security/`. As linhas abaixo resumem o log por spec, pelo arquivo e linha mutados.

| Spec | Mortos / mutantes | Sobrevivente |
|---|---|---|
| tests/mutantes/v0441-o1-acao.json | 7 / 7 | nenhum |
| tests/mutantes/v0434-integracao.json | 16 / 16 (as guardas :861 e :1035 marcadas `(erro)`) | nenhum |
| tests/mutantes/placar.json | 8 / 8 | nenhum |
| tests/mutantes/pn6-base-recusada.json | 10 / 10 | nenhum |

`bin/forge-mutante --conferir --base 29987a374`: `conferidas: o trecho de cada spec do diff está no lugar`, rc=0. `--cobertura`: só specs editadas, sem condição mudada, rc=0.

### Não rodado aqui
- `bin/forge-mutante` local: recusado (`semáforo da máquina saiu 3`, CPU acima do teto). A prova de mutação é a do CI.
- `forge-testes --vermelho`: barrado duas vezes pela fila do `R-TETO`. O diff não muda produção, então ele não provaria; a prova da asserção nova é a comparação com o teste da base acima.
