---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-promover-frontmatter-leitor
commit: c11f6ed64a5bee8d11b0af017f87673618835a27
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 promover-frontmatter-leitor (E1.2428, PR 1540)

- ci: c11f6ed64a5bee8d11b0af017f87673618835a27 verde
Run 49666630922 do head: tudo concluído e verde, fora `bateria (espera parecer)`, que espera este parecer; as duas `mutação (specs do diff)` passaram.

## Critério → teste → resultado
| Critério (E1.2385) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `contrato: 0` com chave indentada para a promoção (`parecer ''`) | `Pareceres.test_contrato_zero_com_frontmatter_com_erro_segue_parando` (subTest indentada) | chave fora da coluna 0 | passou; cai na base |
| `contrato: 0` com chave maiúscula (`Parecer: reprovado`) para | mesmo teste (subTest maiuscula) | chave com maiúscula | passou; cai na base |
| `contrato: 0` com chave repetida para | mesmo teste (subTest repetida) | chave repetida | passou; cai na base |
| Linha em branco no frontmatter segue fora da conta | `Pareceres.test_contrato_zero_com_linha_em_branco_no_frontmatter_segue_fora_da_conta` | linha vazia aceita | passou (guarda de regressão: passa na base, esperado) |
| Antigo limpo segue fora da conta; `contrato: 0` com `parecer` segue parando | testes existentes de `Pareceres` (12 no módulo, OK no CI) e P1 realinhado | caso comum e `parecer` presente | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho b6ae261de659e55ca30063d43b25d394a7e3f73e --modulos tests.test_promover_homolog` (rc=0), cópia do head 04c348556de9 (só difere de c11f6ed6 pelo parecer de review):
```
revertidos à base: changelog.d/v049-promover-frontmatter-leitor.md, docs/reviews/v049-promover-frontmatter-leitor.md, scripts/promover-homolog.py
tests.test_promover_homolog.Pareceres.test_contrato_zero_com_frontmatter_com_erro_segue_parando · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=73; prova (asserção)=1
```
As três formas (indentada, maiúscula, repetida) caem na base num só teste com subTest.

## Mutação
Carga alta (a máquina está throttled: `cpu.stat` `nr_throttled` 445092 no início e 446041 no fim; sem `cpu.pressure` no cgroup); a rodada local de mutantes não foi feita e vale o job do CI do head: `mutação (specs do diff) (tests/mutantes/v049-promover-frontmatter-leitor.json)` pass e `(…/v049-promover-contrato-zero.json)` pass (F1 a F7 e P1 realinhado). `bin/forge-mutante --cobertura --base b6ae261d` lista as linhas 99, 101, 104 e 149 cobertas por F3/F4/F5/F7/F6 e P1 a P3; nenhuma guarda mudada sem mutante. O `return False` final é inalcançável (frontmatter sem fechamento já dá `campos is None`), equivalente aceito.

## Janela de carga
Início e fim da rodada do vermelho (cgroup, `cpu.stat`): usage_usec 319184302718 e 319746558532; nr_throttled 445092 e 446041. Os dois tempos do módulo (H 56,6 s, B 51,6 s) são de rodada sob carga, sem veredito de velocidade pedido aqui.

## Achados
- A1 (recomendado) scripts/promover-homolog.py:49 · a regex CHAVE copia a de ler_frontmatter (bin/forge-check) sem teste que prenda as duas; mesma classe do A1 do review. Vira cartão depois do merge.
