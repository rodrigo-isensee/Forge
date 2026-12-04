---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-arvore
commit: 38656bb603d5d8a88918ac0edba5cbfd65ba878f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1177, E1.203, revalidação)

Volta por delta: `forge-check parecer delta` de `ee59089e..38656bb6`; no domínio, só `bin/forge-abrir-pr`. A rodada anterior (reprovado em `ee59089e`) fica no git.

Gatilhos: controle do Forge (portão do `forge-abrir-pr` que confere as specs de mutante antes do PR).

## Delta lido
- `bin/forge-abrir-pr:58`: o portão passa `"--rev", "HEAD"` ao `forge-mutante --conferir --base`, então julga as specs do commit do PR (o mesmo que o portão exige igual ao remoto), não a árvore. É a correção mínima pedida no A1.
- Nenhum outro consumidor de `forge-mutante --conferir` sem `--rev` no domínio: `scripts/varredura-divida.py:73` usa `--todas` (lê o HEAD, como antes do I-074).
- Testes: `tests/test_forge_abrir_pr.py` `test_spec_quebrada_no_commit_e_mexida_so_na_arvore_sai_1_sem_gh` (S2 e S3 pelo portão, sem chamar o `gh`) e `tests/test_forge_mutante.py` `test_rev_head_le_a_spec_quebrada_do_commit_mesmo_corrigida_ou_apagada_na_arvore` (S1 a S3), rodados aqui: OK. Mutante `AT11` (tira o `--rev HEAD`), rodado aqui com a carga em 4.64: morreu.

## Achados anteriores
- A1 (bloqueante): fechado em `7abb4c19` (`bin/forge-abrir-pr:58`); S1 a S3 viraram teste e o mutante AT11 morre.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head 38656bb6 todo verde (`gh pr checks 1177`, rc 0, instalação incluída). Ferramenta de varredura de segredos ausente no PATH (lacuna; o delta não toca configuração nem credencial).
