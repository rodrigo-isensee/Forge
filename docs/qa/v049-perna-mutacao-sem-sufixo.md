---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-perna-mutacao-sem-sufixo
commit: d3810c1a4cabe7426a68cbb52d0eae2d51a97c54
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (E1.2314, PR 1509, perna da mutação sem sufixo)

Defeito: a matriz vazia do job de mutação (PR sem spec de mutante no diff) gera o check `mutação (specs do diff)` sem sufixo, e `checks_ruins` (bin/forge-check:1811-1814) o dava como exigido ausente. O conserto aceita o nome igual à base, além do nome com ` (<valor>)`.

## Critério → teste → resultado
O pedido não tem `CA-n` de UX; as obrigações vêm do brief da etapa E1.2311 e do cartão da etapa E1.2314.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Perna sem sufixo em pass conta como a perna da família | `ProvaDoCi.test_perna_sem_sufixo_da_matriz_vazia_conta_e_segue_o_criterio` (1.º assert) | nome igual à base, sem ` (` | passa no head; falha na base |
| Perna sem sufixo em fail ou pendente barra, com o mesmo critério das pernas com sufixo | o mesmo teste, subTest `fail` e `pending` | bucket diferente de pass | passa no head |
| Nome que só começa com a base (`x` colado, `(x)` sem espaço, ` extra`) não conta | o mesmo teste, 3 subTests | prefixo sem o separador ` (` | passa no head |
| Perna sem sufixo de outro workflow não substitui a do CI | o mesmo teste, último assert | workflow errado | passa no head |
| Par de nome exato (fora de família) segue achado pelo nome; par sem ` (*)` não vira família | o mesmo teste e `test_s1_pernas_da_matriz_da_mutacao_do_1447` (existente) | par sem `(*)` | passa no head |
| Teste falha sem o conserto | `forge-testes --vermelho` | n/a | prova (asserção), 1 de 43 |

## Cenários e resultado real
- Vermelho antes do verde (rodado por mim): `bin/forge-testes --vermelho dd7ed1f3bcf4dc82703df00dc25474c74a1c3c97 --modulos test_forge_pronto`, rc=0. Saída: `vermelho: base=dd7ed1f3bcf4 head=d3810c1a4cab módulos=test_forge_pronto (restrito por --modulos)`; `revertidos à base: bin/forge-check, changelog.d/v049-perna-mutacao-sem-sufixo.md`; `...test_perna_sem_sufixo_da_matriz_vazia_conta_e_segue_o_criterio · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=42; prova (asserção)=1`.
- Cobertura de mutantes: `bin/forge-mutante --cobertura --base dd7ed1f3bcf4dc82703df00dc25474c74a1c3c97`, rc=0: `coberta · bin/forge-check:1813` e `coberta · bin/forge-check:1814`, cada linha de guarda mudada com mutante declarado. Duas guardas mudadas, cinco mutantes (nome igual à base, par sem `(*)`, workflow, ramo da perna, ramo do nome exato).
- Mutantes: `bin/forge-mutante tests/mutantes/v049-perna-mutacao-sem-sufixo.json`, rc=0, `pedido=v049-perna-mutacao-sem-sufixo rev=d3810c1a4cab`: os 5 mutantes `morreu`, nenhum sobrevivente. O mutante da guarda `par sem (*) não é família` morreu por erro do teste sob o mutante (`(erro) o teste declarado deu erro sob o mutante e passa sem ele`), que o `forge-mutante` aceita como morte com o controle verde; o job `mutação (specs do diff)` do CI do head também passou.
- Diff do domínio: 4 arquivos (bin/forge-check 1 linha de lógica, teste novo, spec de mutantes, fragmento de changelog). Sem mudança de contrato nem de UX. Sem `skip` no teste novo.
- Janela de carga: cgroup sem `cpu.pressure`; `cpu.stat` no início `nr_throttled 305056, throttled_usec 34492028387`, no fim `nr_throttled 305069, throttled_usec 34492176591` (13 períodos, 0,15 s de throttling na janela da rodada de cerca de 40 s): sem pressão que invalide o veredito.
- Intermitência: a rodada foi uma só por comando; sem falha instável observada.
- ci: d3810c1a4cabe7426a68cbb52d0eae2d51a97c54 verde
- suíte: bin/forge-testes --vermelho (à mão, só o módulo que o diff toca) rc=0 módulos=test_forge_pronto; a suíte inteira é a do CI do head (run 49526798824, sha d3810c1a4cab), concluída verde: `suíte (python 3.12, parte 1/10)` a `10/10`, `teto de pulados`, `mutação (specs do diff) (tests/mutantes/v049-perna-mutacao-sem-sufixo.json)`, `bateria (passos)`, `(verificações longas)`, `(python 3.14)`, `catraca (conferência)`; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam o parecer e o rótulo. A suíte inteira não foi rerrodada (PARECER-LE-O-CI).

Observações sem bloqueio: o `catraca` com `fail` na lista do `gh pr checks` é o run antigo do corpo velho do PR, que o job `catraca (conferência)` do head supera e que este parecer exclui por regra.
