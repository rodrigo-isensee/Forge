---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-arquivos
commit: a24b24b7d580386633e3e4317eba1d40b42c4069
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-abrir-pr-arquivos (E14.482, revalidação do delta da volta)

- ci: a24b24b7d580386633e3e4317eba1d40b42c4069 verde

CI do PR #1003 no head a24b24b7 (run 46289879253): suíte 1 a 5 de 5, teto de pulados, instalação, bateria (passos, pareceres, verificações longas, python 3.14, espera parecer) e catraca, todos pass.

Delta (`forge-check parecer delta`, sem o que veio da develop): `bin/forge-abrir-pr`, `bin/forge-testes`, `tests/test_forge_abrir_pr.py`, as duas specs de mutante e o fragmento do changelog.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 review: parecer só `.md` direto na pasta | ForaDoBriefDireto.test_sonda_s1_do_review; ArquivosDoBrief.test_arquivo_fora_da_linha_sai_1 | docs/devops/run.sh, docs/reviews/x.py, docs/security/sub/x.md | passou; falha na base |
| A2 review: spec só `<pedido>.json` ou `<pedido>-<n>.json` | idem (tests/mutantes/y.json, x0-y.json, v0480-y.json) | spec de outro pedido com prefixo parecido | passou; falha na base |
| A1 segurança: diff com `--no-renames` | ArquivosDoBrief.test_renomeacao_acusa_a_origem_fora_da_linha_sem_gh | origem da renomeação fora da linha | passou; vermelho na base |
| A2 segurança: brief conferido pelo selo | test_brief_fora_de_docs_briefs_sai_1_sem_gh; test_brief_mudado_depois_do_selo_sai_1_sem_gh | brief fora de docs/briefs/; brief alterado após o selo | passou; vermelho na base |
| mapa de `bin/forge-testes` | `test_forge_abrir_pr` na tupla FORGE_CHECK | n/a | presente |

## Vermelho antes do verde
`bin/forge-testes --vermelho 5df50ece~1 --modulos test_forge_abrir_pr` (base = antes da volta): 4 provam por asserção (arquivo_fora, brief_fora_de_docs_briefs, brief_mudado_depois_do_selo, renomeacao), nenhum cai no HEAD:

```
contagem: não prova (passa na base)=20; prova (asserção)=4; sem veredito=1
ForaDoBriefDireto.test_sonda_s1_do_review · H=ok · B=erro · sem veredito
```
A sonda S1 sai "sem veredito" só porque a base importa o módulo e executa `sys.exit(main())` (sem a guarda `__main__`), o que dá erro de carga. Provado à mão, na base com apenas a guarda `__main__` acrescentada e o teste do head: `FAILED (failures=1)` na asserção da lista de faltas (a base aceita `docs/devops/run.sh`, `docs/reviews/x.py` e `tests/mutantes/v0480-y.json`). Local: `python3 -m unittest tests.test_forge_abrir_pr`: 25 testes, OK.

## Mutantes
`bin/forge-mutante tests/mutantes/v048-abrir-pr-arquivos.json tests/mutantes/v048-abrir-pr-arquivos-2.json`:

```
M1 · morreu · bin/forge-abrir-pr:163
M2 · morreu · bin/forge-abrir-pr:137
M3 · morreu · bin/forge-abrir-pr:84
M4 · morreu · bin/forge-abrir-pr:84
M5 · morreu · bin/forge-abrir-pr:81
M6 · morreu · bin/forge-abrir-pr:81
M7 · morreu · bin/forge-abrir-pr:82
M8 · morreu · bin/forge-abrir-pr:84
N1 · morreu · bin/forge-abrir-pr:158
N2 · morreu · bin/forge-abrir-pr:159
N3 · morreu · bin/forge-abrir-pr:160
N4 · morreu · bin/forge-abrir-pr:82
N5 · morreu · bin/forge-abrir-pr:138
N6 · morreu · bin/forge-abrir-pr:190 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
```
14 de 14 mortos, nenhum sobrevivente.
