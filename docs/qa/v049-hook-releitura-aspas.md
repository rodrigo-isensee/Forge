---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hook-releitura-aspas
commit: f6aca3d686ec127ec521e83d147d257411d97e81
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 releitura das aspas literais (PR 1441, E1.1905, revalidação no f6aca3d6)

- ci: f6aca3d686ec127ec521e83d147d257411d97e81 verde

Escopo: só o delta desde o 6ec29155 (aprovado em E1.1871). `gh pr view 1441 --json headRefOid` = f6aca3d6 antes de começar. Delta do domínio: `hooks/conformidade.py` (aspa dupla de fora também vira `_`; a segunda leitura passa a valer para palavra com `"`), `tests/test_hook_releitura_aspas.py` (casos de `\"` em ESCONDIDOS, 1 legítimo, `test_aspa_dupla_de_fora_vira_sublinhado`) e as specs `tests/mutantes/v049-hook-releitura-aspas*.json` (RA2, RA9, RA16 reescritos; RA25 e RA26 novos em `-3.json`). O resto do diff (`bin/forge-testes`, `test_pq_sem_variavel_skills`, changelogs, medida do corpus) é de outros pareceres ou de merge da develop.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1/S1 a S4 (segurança): `"\"$(P)\""` e variantes com `'` não escondem a substituição | `ReleituraAspas.test_aspas_simples_literais_nao_escondem_a_substituicao` (5 casos novos em ESCONDIDOS) | aspa dupla escapada que sobra literal após o `shlex`; atribuição; `git commit -m` | passou; vermelho na base |
| Legítimo com `\"` e `$(true)` segue livre | `test_legitimos_seguem_livres_e_a_sentinela_nao_roda` (1 caso novo) | falso positivo | passou (guarda de regressão) |
| Troca da aspa dupla de fora | `TrocaDasAspasDeFora.test_aspa_dupla_de_fora_vira_sublinhado` | `"` fora do `$(…)` vira `_` | passou; vermelho na base |

## Vermelho antes do verde
`bin/forge-testes --vermelho 6ec29155 --modulos test_hook_releitura_aspas`, rc=0:

```
vermelho: base=6ec29155d465 head=f6aca3d686ec módulos=test_hook_releitura_aspas (restrito por --modulos)
revertidos à base: ... hooks/conformidade.py ...
...ReleituraAspas.test_aspas_simples_literais_nao_escondem_a_substituicao · H=ok · B=falha · prova (asserção)
...TrocaDasAspasDeFora.test_aspa_dupla_de_fora_vira_sublinhado · H=ok · B=falha · prova (asserção)
(os outros 12 · H=ok · B=ok · não prova (passa na base): guardas e ramos já cobertos)
contagem: não prova (passa na base)=12; prova (asserção)=2
```

Os dois testes novos do delta caem sem a correção e passam com ela.

## Mutação
`bin/forge-mutante` não rodou: "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00" (duas tentativas, nada executado). Fiz à mão, como o brief permite, numa cópia em `$TMPDIR` com `PYTHONDONTWRITEBYTECODE=1`: aplicado o `de`→`para` de cada spec e rodados os testes declarados. Controle sem mutante: rc=0.

```
controle 0
RA2  MORREU 1 FAILED (failures=19)
RA9  MORREU 1 FAILED (failures=14)
RA16 MORREU 1 FAILED (failures=1)
RA25 MORREU 1 FAILED (failures=1)
RA26 MORREU 1 FAILED (failures=1)
```

Os cinco mortos. Mutantes RA1 a RA24 restantes (não tocados pelo delta) valem pela rodada de E1.1871.

## Suíte
Não rerrodei a suíte. `gh pr checks 1441` no head f6aca3d6: suíte 3.12 partes 1 a 10, bateria 3.14, instalação 3.14, passos, pareceres, verificações longas, teto de pulados, árvore já provada, bateria (suíte verde, falta parecer): pass. Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Bugs
Nenhum.
