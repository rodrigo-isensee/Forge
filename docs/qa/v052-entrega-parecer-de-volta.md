---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-parecer-de-volta
commit: d9b21280a0564bc37d4245949086ee79a3776a32
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2027-01-01
---
# QA: v052, E900.1585 (PR 2069, recusa no selo do parecer de outra branch)

Aprovado. O caso do cartão é recusado no selo, com o que corrigir, e a amostra de briefs reais não ganhou recusa.

afrouxamento real: não. O diff só acrescenta recusa no selo; a conferência da entrega não muda, e os dois testes antigos só passam a copiar o módulo novo.

- ci: d9b21280a0564bc37d4245949086ee79a3776a32 verde

## Achados

- A1 (recomendado) bin/forge_parecer_de_volta.py:30 · A regra lê a branch local antes de origin: com a local atrasada, o parecer já reescrito em origin é recusado no selo. Severidade baixa; `branch:` no Entregar destrava. Vira cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A recusa diz o que corrigir | `SeloLigado.test_parecer_de_outra_branch_nao_sela`, `Selo.test_t1_*` | três etapas de portão | passou |
| Brief legítimo sela igual | `Selo.test_t2_*`, `test_t3_*`, `test_t6_*`, `SeloLigado` (próprio, reescrito, conferida) | head conferido, só parecer depois | passou |
| Herança da base não dispensa | `Selo.test_t4_*`, `test_t5_*` | Base-sha ilegível, conferida já na develop | passou |
| Nome parecido, modelo, subpasta, nome com controle | `Selo.test_t8_*`, `test_o_modelo_*`, `test_so_o_parecer_*`, `test_nome_do_parecer_*` | nome exato, raiz da pasta | passou |
| Conferência da entrega não afrouxa | `EntregaNaoAfrouxa` | recusas de hoje | passou |
| Briefs reais seguem selando | medidas abaixo | briefs do v052 | nenhuma recusa nova |

A coluna resultado dos testes automáticos vem do CI do mesmo head.

## Vermelho antes do verde
`bin/forge-testes --vermelho 0bb79246dde1bdb4f91f96953813b2657bd59e2f --modulos test_parecer_de_volta`:

```
vermelho: base=0bb79246dde1 head=d9b21280a056 módulos=test_parecer_de_volta (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_parecer_de_volta.py, changelog.d/v052-entrega-parecer-de-volta.md, docs/indice-forge.md
tests.test_parecer_de_volta.SeloLigado.test_parecer_de_outra_branch_nao_sela · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=25; prova (asserção)=1
```

Os testes da classe `Selo` saem "passa na base" porque o processo que os executa ainda acha o módulo novo no `bin/` da cópia de origem; a prova deles é a mutação.

## Mutação
- Specs `tests/mutantes/v052-entrega-parecer-de-volta.json` (16) e `-2.json` (14), nenhum equivalente: os dois checks de mutação do CI passaram no mesmo head.
- `bin/forge-mutante --cobertura --base 0bb79246dde1bdb4f91f96953813b2657bd59e2f`: rc=0, toda condição mudada tem mutante declarado.

## Briefs reais (só leitura)
- Regra isolada, com o `Revisar-sha:` de cada brief como head: 878 briefs de portão do v052 com parecer em `arquivos:`, 784 avaliados, 94 sem o commit na cópia, 0 com parecer de outra branch.
- `forge-check brief` do head nos 875 presentes no início da rodada, com as branches de hoje: 0 linhas `parecer:`, 0 Traceback. Só cerca de 105 ainda têm a branch, então esta medida vale menos que a de cima. Todos saem `reprovado` pelo estado atual.
- Base contra head em 40 briefs sorteados: a saída só difere no caminho do agente e no aviso de versão.
- Tempo nos 40: mediana 2,30 s na base e 2,30 s no head (total 91,4 s e 93,1 s, com 3 em paralelo). Sem lentidão mensurável.

## Sondas
- S1 · parecer de outra branch declarado, brief de review, QA e segurança · espera: recusa com a correção · obtido: recusa
- S2 · frontmatter com `branch:` entre aspas, mesma branch · espera: recusa, como na entrega · obtido: recusa
- S3 · Entregar com `branch: <a do brief>` seguido de dois-pontos ou em linha quebrada · espera: sela · obtido: sela
- S4 · Entregar com `Branch:` maiúsculo ou nome em negrito · espera: recusa com a correção · obtido: recusa
- S5 · branch local atrasada, parecer já reescrito em origin · espera: sela · obtido: recusa (A1)
- S6 · entrega conferida e depois merge da develop na branch · espera: recusa até nova conferência · obtido: recusa

## Não verificado
- Suíte inteira: só no CI (`R-QA`).
- `brief selar` nos briefs reais: proibido pelo brief; coberto por `SeloLigado` em repositório temporário.
- Acessibilidade e E2E: não se aplicam.
