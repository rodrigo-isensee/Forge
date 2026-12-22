---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-publica-marca
commit: 1dbe5d49cd6dbee354dd4caf1b2146703823e964
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049-versao-publica-marca (PR-1c2, PR 1652)

- ci: 1dbe5d49cd6dbee354dd4caf1b2146703823e964 verde
Lido do `gh pr checks 1652`: todos concluídos e verdes no head, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes por desenho; as duas specs de mutação do diff verdes no CI.

## Achados
- A1 (bloqueante) .github/workflows/release.yml:79 · a condição "sem tag anterior pula a marca" (`[ -n "$anterior" ]`) não tem teste: trocá-la por `true` sobrevive à suíte do módulo. A ADR 0021 item 4 e o brief pedem caso de teste para cada condição que pula a marca.
- A2 (bloqueante) .github/workflows/release.yml:79 · a escolha da tag anterior (exclui a própria tag com `grep -vxF`, ordena com `sort -V | tail -n 1`) não tem teste: tirar a exclusão ou trocar `tail` por `head` sobrevive. Errar a base faz `sem-guarda-cabe` medir o diff errado e marcar release que toca guarda.
- A3 (bloqueante) tests/mutantes/v049-versao-publica-marca.json:1 · as specs não trazem mutante para a linha da tag anterior (linhas 79 e 80 do workflow), guarda nova do diff; mutante sobrevivente bloqueia até virar teste ou equivalente aceito. Reconferir com `--base` no delta.
- A4 (recomendado) tests/test_ci_workflow.py:743 · os cinco testes leem o texto do `run`; nenhum executa o passo com `gh` e `git` falsos (como os outros testes da classe de CI). Marca já existente (POST recusado, job vermelho) só vale pela escolha do `POST`; um teste executando o passo com o `gh api` falhando provaria o rc.
- A5 (recomendado) tests/test_ci_workflow.py:774 · `test_o_job_segue_sem_permissao_nova` e `test_sem_patch_nem_force_no_passo` passam na base (guardas negativas, sem vermelho); aceitável como invariante, mas não provam entrega nova.

## Critério → teste → resultado
O pedido não traz `CA-n`; as obrigações são as quatro condições e a escrita da ref (ADR 0021, item 4), mais V1.1a e V1.1g.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ref só depois do `gh release create`, na ordem das condições | `test_as_quatro_condicoes_vem_nesta_ordem_depois_do_release_create` | ordem; `exit 0` de tag existente antes | passou; mutantes da ordem, da conferência `sem-guarda-cabe` e do SemVer morreram |
| Notas: primeira linha não vazia exata `Guarda: não`, sem strip | `test_a_primeira_linha_das_notas_e_comparada_byte_a_byte_sem_strip` | linha indentada, espaço | passou; mutante com `xargs` morreu |
| SemVer antes de virar nome de ref | mesmo teste da ordem | versão fora do formato | passou; mutante morreu |
| `sem-guarda-cabe` rc 0 | mesmo teste da ordem | diff toca guarda | passou; mutante morreu |
| Sem tag anterior pula a marca | nenhum | sem tag anterior | SEM TESTE (A1) |
| Escolha da tag anterior | só `"$anterior" "$GITHUB_SHA"` presente | própria tag, mais nova | SEM TESTE (A2) |
| Marca já existente: POST, nunca PATCH | `test_a_chamada_e_post_com_a_ref_pelo_shell_e_sem_interpolacao_no_run`, `test_sem_patch_nem_force_no_passo` | regravar marca | passou (só texto, A4) |
| Sem permissão nova nem `${{` no `run` | `test_o_job_segue_sem_permissao_nova` | permissão | passou (não prova na base, A5) |

## Cenários e resultado real
Vermelho antes do verde, rodado por mim:

```
vermelho: base=b673bde27d1e head=1dbe5d49cd6d módulos=test_ci_workflow (restrito por --modulos)
MarcaSemGuardaNaRelease.test_a_chamada_e_post_com_a_ref_pelo_shell_e_sem_interpolacao_no_run · H=ok · B=falha · prova (asserção)
MarcaSemGuardaNaRelease.test_a_primeira_linha_das_notas_e_comparada_byte_a_byte_sem_strip · H=ok · B=falha · prova (asserção)
MarcaSemGuardaNaRelease.test_as_quatro_condicoes_vem_nesta_ordem_depois_do_release_create · H=ok · B=falha · prova (asserção)
MarcaSemGuardaNaRelease.test_o_job_segue_sem_permissao_nova · H=ok · B=ok · não prova (passa na base)
MarcaSemGuardaNaRelease.test_sem_patch_nem_force_no_passo · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=56; prova (asserção)=3   (rc=0)
```

Mutantes das duas specs do pedido (`bin/forge-mutante` nas duas, no head):

```
forge-mutante: pedido=v049 rev=1dbe5d49cd6d
M1 · morreu · .github/workflows/release.yml:82
M2 · morreu · .github/workflows/release.yml:81
M3 · morreu · .github/workflows/release.yml:78
N1 · morreu · .github/workflows/release.yml:77
N2 · morreu · .github/workflows/release.yml:73
```

Mutantes que somei (spec minha, fora do repositório) para as condições sem teste: troca de `[ -n "$anterior" ]` por `true`, retirada de `grep -vxF "$tag"` e troca de `tail -n 1` por `head -n 1` no `anterior=`. As três sobreviveram (saída `sobreviveu · .github/workflows/release.yml:80`, `:79`, `:79`), o que sustenta A1 e A2.

Conferência do diff: ADR 0021 coerente com o workflow (quatro condições, POST, sem permissão nova); changelog e índice de ADRs presentes. A devolução pede teste para as duas guardas (de preferência executando o passo com `git` e `gh` falsos) e mutante para cada uma; no retorno, `forge-check parecer delta` lista o que reter.
