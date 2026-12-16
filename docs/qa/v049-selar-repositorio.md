---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: fe8b210b9ef58f46bbb2299429776ed8d626e1b0
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 selar-repositorio, revalidação da volta 2 (E1.2538, PR 1558)

Delta 5cf70202..fe8b210b (E1.2528, `forge-check parecer delta`): `bin/forge-check` (função `copia_fora_do_sha`, chamada nos dois retornos de `corrigir_revisar_sha`; âncora do `git -C` ancorada no texto de `linha_da_copia_local`), `skills/checagem-do-brief/por-tema.md`, `changelog.d`, `tests/test_selo_repositorio.py` (5 testes novos) e `tests/mutantes/v049-selar-repositorio-4.json` (5 mutantes novos). Nada fora disso se relê.

- ci: fe8b210b9ef58f46bbb2299429776ed8d626e1b0 verde

`gh run view 49777039194` (CI do sha): suíte 1/10 a 10/10, bateria (passos, python 3.14, verificações longas), instalação, teto de pulados, mutação (lista das specs) e as 4 specs de mutação do diff em success; falham só `bateria` e `bateria (pareceres)`, que esperam parecer e rótulo. Catraca (conferência) em success. Os commits depois do sha (4ffd63ba e 83792841) tocam só `docs/reviews/` e `docs/security/` (`git diff --name-only fe8b210 83792841`).

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sha da cópia no corpo diferente do Revisar-sha reprova (segurança A4) | test_s6_so_o_corpo_editado_reprova | corpo editado, cabeçalho intacto | passou (vermelho na base) |
| Sufixo do `-parecer-` do corpo diferente reprova | test_s6_so_o_sufixo_do_corpo_editado_reprova | sufixo de 12 | passou (vermelho na base) |
| Revisar-sha editado com a branch que anda reprova | test_s4_revisar_sha_editado_com_a_branch_que_anda_reprova | cabeçalho regravado × corpo | passou (vermelho na base) |
| Revisar-sha apagado com a branch que anda reprova | test_s5_revisar_sha_apagado_com_a_branch_que_anda_reprova | cabeçalho ausente; brief intacto | passou (vermelho na base) |
| Exemplo de `git -C` fora da linha da cópia não reprova (review A1, S1) | test_exemplo_de_git_c_fora_da_linha_da_copia_nao_reprova | âncora do texto gerado | passou (vermelho na base) |

## Provas
- Vermelho antes do verde: `bin/forge-testes --vermelho 5cf70202 --modulos tests.test_selo_repositorio`, rodado por mim: lista "mantidos no HEAD: tests/mutantes/v049-selar-repositorio-4.json, tests/test_selo_repositorio.py"; "contagem: não prova (passa na base)=23; prova (asserção)=5". Os 5 provam por asserção (B=falha, H=ok): s4, s5, s6 (corpo), s6 (sufixo) e o do exemplo de `git -C`. Os 23 restantes são controles anteriores ao delta.
- Mutantes: a mutação local é barrada pelo semáforo do sandbox, como o brief previu; a prova é o CI do sha. O job `mutação (specs do diff) (tests/mutantes/v049-selar-repositorio-4.json)` do run 49777039194 concluiu success (e o do head 83792841, run 49785336301, também), e o `bin/forge-mutante` sai com 0 só se todos morreram. Conferi a spec contra o diff: as 5 guardas novas (condição `shas`/`sufixos` em duas metades, os dois retornos de `corrigir_revisar_sha` e a âncora do `git -C`) têm cada uma um mutante, com o teste que deve cair; os 23 anteriores seguem nas 4 specs, também em success. Sem guarda do diff sem mutante.
- Janela de carga: n/a (mudança de regra, sem velocidade nem E2E).

## Fora do meu domínio, para ciência
O parecer de segurança no head (A5) aponta que `copia_fora_do_sha` só lê sha de 40 em minúsculas; ref, sha curto ou maiúsculo no `worktree add` passam. Está fora dos 5 critérios do delta e é bloqueio da segurança, não meu; quem corrigir deve somar teste e mutante, e o QA reteste o delta seguinte.
