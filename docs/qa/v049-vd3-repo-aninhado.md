---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-repo-aninhado
commit: ea38145f60e41e61e61de871b1b49d87c5880f8e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-22
---
# QA: v049 VD-3 no repositório git dentro do projeto (PR 1668, volta 1, E1.3427)

- ci: ea38145f60e41e61e61de871b1b49d87c5880f8e verde
`gh pr checks 1668` no head ea38145f: suíte 3.12 partes 1 a 10, teto de pulados, instalação 3.14, mutação das quatro specs do diff, passos, verificações longas, conferência da catraca e parecer-review: pass. Pendentes só `bateria (pareceres)`, `bateria (espera parecer)`, `catraca (espera rótulo)` e `pareceres`.

afrouxamento real: não. Nos arranjos sondados, onde a 0.50.4 ou a develop bloqueiam, o head bloqueia.

## Achados
- A1 (recomendado) bin/forge-check:13622 · (negocio) só o 1.º marcador entra: repo sem marcador dentro do clone ou worktree em .forge/wt, ou sob subpasta marcada sem cache, segue calado com o projeto atrasado; igual na 0.50.4 e na develop.
- A3 (recomendado) bin/forge-check:13622 · (negocio) fora do delta: .forge/versao do próprio projeto ilegível (link para nome longo, Python 3.12) faz a guarda só avisar com atraso provado; igual na 0.50.4, na develop e no head anterior.

## Notas sobre os achados
A2 (bloqueante da volta anterior) fechado: a procura usa `next()` sobre gerador e para no 1.º marcador; a reprodução e o mutante que volta à lista com `[:1]`, pedidos na volta, estão no diff. Teste de negócio de A1 e A3: dúvida (mudaria quando o comando bloqueia), vão ao dono. A1 segue do parecer anterior.

## As duas trocas de `is_file` por `arquivo_existe`
São parte do conserto; nenhuma tira bloqueio. Antes, o erro de leitura no 3.12 subia até `avaliar_versao`, que o converte em aviso e abandona a avaliação inteira; agora só aquela prova fica de fora e as outras seguem.

- `ler_o_cache`: cache ilegível vale `erro`, e o mais grave decide. Passa de aviso a bloqueio quando há outra prova de atraso; sozinho, segue aviso.
- `copias_de_estado`: marcador ilegível de `<P>` deixa de levantar erro; `<P>` entra pela prova do doutor. Passa de aviso a bloqueio com atraso no clone ou em `<P>`.
- Outro veredito que muda: marcador de `<P>` ilegível, sem cache nenhum, rodado no clone com marcador. A develop e o head anterior avisam (`versão não conferida`); o head segue calado, como a 0.50.4. Não há atraso a provar nem bloqueio perdido.
- `autorias` também chama `copias_de_estado`: com o marcador de `<P>` ilegível e sem `versao-nova` em `<P>`, lê só o registro do clone, em vez de levantar erro. Visto no código, sem teste; não muda o veredito da versão.

## Critério → teste → resultado
Sem especificação de UX (correção de controle). Obrigações do brief (E1.3427).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A2 fechado: ilegível acima do projeto não derruba a prova | `ErroDeLeitura.test_forge_ilegivel_acima_do_projeto` e sonda | raiz, subpasta, repo de dentro, clone, worktree | passou |
| Trocas por `arquivo_existe` não tiram bloqueio | sonda diferencial das quatro versões | cache e marcador ilegíveis | passou |
| Testes novos falham contra o head anterior | `forge-testes --vermelho 9863f11c` | código anterior | passou: os 5 novos provam |
| Testes do módulo no head | `python3 -m unittest tests.test_vd3_sem_marca` | n/a | passou: 53 |
| Mutantes morrem | jobs de mutação do CI | linhas de guarda do diff | passou: 31 mortos (8, 8, 7 e 8), nenhum sobrevivente |

## Cenários e resultado real
Sonda própria: projeto descartável no scratchpad, `avaliar_versao(cmd=pr)` de cada versão (`git archive` de v0.50.4, 67aa9d5c, 3fb28763 e ea38145f, as quatro com 0.50.4 no manifesto), cache `defasado` com `ultima` 999.0.0, `Path.is_file` na regra do 3.12, ilegível por link para um nome longo. `bloq` é bloqueio.

| Arranjo | 0.50.4 | develop | anterior | head |
|---|---|---|---|---|
| `.forge` ilegível acima: raiz, subpasta, clone sem marcador | bloq | bloq | aviso | bloq |
| idem: repo de dentro | bloq | segue | aviso | bloq |
| idem: clone com marcador, worktree | segue | bloq | aviso | bloq |
| cache ilegível no repo de dentro | bloq | aviso | aviso | bloq |
| cache ilegível na worktree | aviso | bloq | aviso | bloq |
| cache ilegível no clone | aviso | aviso | aviso | bloq |
| cache de `<P>` ilegível, atraso no clone (com e sem marcador em `<P>`) | bloq | aviso | aviso | bloq |
| só o cache ilegível | aviso | aviso | aviso | aviso |
| marcador de `<P>` ilegível, atraso só no clone marcado | bloq | aviso | aviso | bloq |
| marcador de `<P>` ilegível, atraso em `<P>`, clone marcado | segue | aviso | aviso | bloq |
| marcador de `<P>` ilegível, sem cache, clone marcado | segue | aviso | aviso | segue |
| marcador de `<P>` ilegível, clone sem marcador (com ou sem atraso) | aviso | aviso | aviso | aviso |
| marcador ilegível no repo de dentro ou na subpasta | aviso | aviso | aviso | aviso |
| marcador do projeto ilegível, na raiz (A3) | aviso | aviso | aviso | aviso |
| projeto sem marcador e `.forge` ilegível acima | aviso | aviso | aviso | aviso |
| clone do Forge sem marcador em `.forge/wt`, marcador de `<P>` ilegível | aviso | aviso | aviso | aviso |

## Vermelho antes do verde
`bin/forge-testes --vermelho 9863f11c --modulos test_vd3_sem_marca`, rc=0 (o código de 9863f11c é o mesmo do head anterior, 3fb28763):
```
vermelho: base=9863f11c959a head=ea38145f60e4 módulos=test_vd3_sem_marca (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v049-vd3-repo-aninhado.md
tests.test_vd3_sem_marca.ErroDeLeitura.test_cache_ilegivel_da_worktree · H=ok · B=erro · prova (exceção)
tests.test_vd3_sem_marca.ErroDeLeitura.test_cache_ilegivel_do_repositorio_de_dentro · H=ok · B=erro · prova (exceção)
tests.test_vd3_sem_marca.ErroDeLeitura.test_forge_ilegivel_acima_do_projeto · H=ok · B=erro · prova (exceção)
tests.test_vd3_sem_marca.ErroDeLeitura.test_marcador_ilegivel_do_projeto_no_clone_com_cache_proprio · H=ok · B=erro · prova (exceção)
tests.test_vd3_sem_marca.ErroDeLeitura.test_so_o_cache_ilegivel_segue_aviso · H=ok · B=erro · prova (exceção)
contagem: não prova (passa na base)=48; prova (exceção)=5
```

## Mutantes
Valem os jobs de mutação do CI no head (`rev=b2d1a8a9`, merge de 67aa9d5c com ea38145f); não rodei na estação. Mortos: `v049-vd3-repo-aninhado` 8, `v049-vd3-sem-marca` 8, `v049-vd3-sem-marca-2` 8, `v049-vd3-sem-marca-3` 7. `forge-mutante --cobertura --base 3fb28763`, sem linha mudada descoberta:
```
coberta · bin/forge-check:2925 · (specs v049-vd3-repo-aninhado, v049-vd3-sem-marca e v049-vd3-sem-marca-3) · declarado, não provado
coberta · bin/forge-check:13633 · (spec v049-vd3-repo-aninhado) · declarado, não provado
```
A linha 13622 (`next`) tem mutantes mortos no CI; contra 3fb28763 a cobertura não a lista, e contra 67aa9d5c lista como coberta.

## Não verificado
- Suíte inteira: só no CI.
- Python 3.12 real e usuário sem root na estação: o 3.12 é simulado.
- `hooks/parecer.py`, que chama `avaliar_versao`: não sondado à parte.
