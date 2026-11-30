---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-promover-so-parecer-2
commit: 5b07a138b2752630f77bbc349a29bac4edbaa06a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 promover só parecer, volta do passo 1c (E14.725, classe C, E14.735, 1ª rodada, head 5b07a138)

- ci: 5b07a138b2752630f77bbc349a29bac4edbaa06a verde

Diff conferido contra a base cb885d9a: `scripts/promover-homolog.py` (PASTAS_LIVRES = docs/security e docs/devops; documento livre só quando não começa com `---`), o teste, a spec de mutantes e o fragmento. A regra espelha a de `bin/forge-check` (linha 410: `t in PASTAS_LIVRES and not texto.startswith("---")`).

## Obrigação → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.714: .md sem `---` em docs/devops sai da conta, o reprovado ao lado barra | `Pareceres.test_documento_sem_frontmatter_nao_e_parecer_e_sai_da_conta` | docs/devops sem frontmatter; parecer reprovado vizinho | passa (prova: falha na base) |
| A1/A2 do PR 1052: sem `---` em docs/qa e docs/reviews segue rc 1 | `test_sem_frontmatter_fora_da_regra_livre_segue_parando` | pasta de review e QA | passa |
| `---` sem fechamento em security, devops e reviews segue rc 1 | idem (subTests f.md) | abre `---` e não fecha | passa |
| BOM e linha em branco antes do `---` não valem como livre | idem (bom.md, branco.md) | início do texto | passa |
| Com frontmatter e sem `parecer`, para | `test_parecer_sem_frontmatter_ou_sem_valor_para` | `parecer ''` | passa |

## Provas
- Módulo `tests.test_promover_homolog` local: 49 testes, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-promover-so-parecer-2.json` (rev=5b07a138b275): M1 a M5 todos `morreu`, nenhum sobrevivente. Os 5 mutantes cobrem as condições mudadas no diff (pasta, `---`, `elif campos is None`, `if outros`); a lista confere com o diff.
- Vermelho: `forge-testes --vermelho cb885d9a5 --modulos test_promover_homolog`: `prova (asserção)=1`, `não prova (passa na base)=48`. O teste do A1 e A2 passa na base de propósito: é guarda de regressão (a base já barrava tudo), e os mutantes M1, M2 e M4 provam que ele cai quando a guarda some.
- CI do head: todos os checks verdes (suíte 1 a 5/5, catraca, instalação, bateria passos, pareceres e python 3.14), fora `bateria (espera parecer)`, que aguarda este parecer.
