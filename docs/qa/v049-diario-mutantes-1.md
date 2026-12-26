---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-1
commit: 3020e178d9dea4d5a108477b2c85843f95c11632
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 E1.3809 (PR 1718, três mutantes da rodada diária)

afrouxamento real: não. O diff sobre a base `d7dc896a` muda um teste, uma spec de mutantes e o fragmento; `bin/`, `hooks/` e a catraca não mudam, nenhuma asserção sai, e os testes citados pelos dois mutantes equivalentes continuam na spec.

- ci: 3020e178d9dea4d5a108477b2c85843f95c11632 verde

Run 51574883365 (workflow CI) concluído com sucesso no head revisado. No head com os pareceres (`c4db91ec`), o `gh pr checks 1718` sai verde, fora `bateria (espera parecer)`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3809: o teste volta a cair com o M28 | `test_arquivo_sem_frontmatter_na_pasta_nao_quebra_o_veredito` | arquivo da pasta sem frontmatter | passou; cai sem o `or {}` |
| E1.3809: RF12 equivalente | `test_caminho_relativo_recusa_mesmo_sendo_repositorio` | caminho relativo | passou; CI: equivalente |
| E1.3809: RF14 equivalente | `test_sem_branch_sai_sem_copia` | sem `--branch` | passou; CI: equivalente |

## Cenários e resultado real
- **M28 cai pelo motivo certo.** Retirei o `or {}` de `bin/forge-check:3806` na minha cópia: o teste deu `AttributeError: 'NoneType' object has no attribute 'get'` em `veredito_trocado`, linha 3807. É a quebra que a guarda barra. Restaurada a linha, a árvore ficou limpa e o teste passou.
- **Caso antigo (nota que não cita o sha) segue coberto.** Essa nota é descartada antes da leitura, em `bin/forge-check:3804`, e não chega ao frontmatter. O descarte tem prova própria em `test_so_le_a_versao_que_cita_o_sha_revisado`, que põe na pasta um arquivo que não cita o sha e exige que só o `x.md` seja lido. Sem o descarte, a nota sem frontmatter seria lida e cairia na guarda que o teste do M28 agora prova.
- **RF12 e RF14.** `real` e `copia` são texto ou `None`; com `None` ou texto vazio, `valor_de_shell_seguro("raiz", ...)` não casa a forma fechada e devolve `None`. A decisão é a mesma com e sem o teste retirado. O job de mutação do PR (159418626499) marca os dois como `equivalente` e os outros da spec mostrados como `morreu`.
- **Vermelho antes do verde:** o PR não muda código de produção, então `forge-testes --vermelho` não se aplica; a prova do teste mudado é o mutante acima.

## Não executado aqui
- `bin/forge-mutante` local, inclusive a rodada oficial do M28: a spec dele não mudou e o CI do PR não a roda. A prova do M28 neste parecer é a troca à mão.
- Suíte completa: só a do CI.
