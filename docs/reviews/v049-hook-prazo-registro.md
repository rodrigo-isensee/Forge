---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo-registro
commit: 292aff302eca26d2126e61ff74ad21144af69112
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1220, E1.529)

Revalidação do code review do PR 1220 no head `292aff30`, só no delta da volta 1 (H3). A 1.ª rodada (E1.518, head `1074daa1`) reprovou por A1 e A2.

- ci: 292aff302eca26d2126e61ff74ad21144af69112 verde
- Detalhe do CI: `gh pr checks 1220` no head: suíte 1 a 10/10, instalação, baterias, `catraca (conferência)` e `catraca` verdes (runs 47538012158 e 47538012151).
- Delta lido: `forge-check parecer delta docs/reviews/v049-hook-prazo-registro.md`, intervalo `1074daa1..292aff30`, no domínio `changelog.d/v049-hook-prazo-registro.md`, `tests/mutantes/v049-hook-prazo-registro.json` e `tests/test_pr_hook_prazo.py`; `revalida: sim`. `hooks/_comum.py` não muda no delta.
- Teste afetado, rodado aqui: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_pr_hook_prazo` → `Ran 39 tests`, `OK`. Mutante: nenhum rodado nesta máquina (brief); a mutação fica com o CI.

## Parecer
**Aprovado.** Os bloqueantes da 1.ª rodada fecharam.

Conferido no delta:
- **A1 fechado.** A spec `tests/mutantes/v049-hook-prazo-registro.json` declara R1 e R2 na guarda de `hooks/_comum.py:2759` (recuo `or (raiz_de_estado(declarada) if declarada else None)` trocado por `or declarada` e por `or None`) e R3 a R5 na de `:2772` (`if self.medir` trocado por `True`, `False` e `not`). Cada `de` aparece uma vez no arquivo e cada troca compila. A `catraca (conferência)` que reprovou por R-QA (S1 da 1.ª rodada) agora está verde no head.
- **A2 fechado.** Teste do ramo de falha de cada guarda, nomeado na spec: `test_raiz_declarada_que_nao_e_projeto_nem_clone_fica_sem_erros_log` (R1: pasta git sem `.forge/` nem manifesto não ganha `.forge/` nem erros.log), `test_copia_do_forge_sem_estado_a_linha_existe` (R2, R4), `test_erro_interno_comum_nao_leva_a_medida_da_maquina` (R3, R5: o erro interno comum sai sem `carga=`, `nucleos=`, `cpu=` e `passo=`) e `test_a_linha_do_prazo_vencido_traz_carga_nucleos_cpu_e_passo` (R4, R5). Testes de comportamento, sem leitura do texto da fonte.
- **A3 fechado.** `test_leitura_que_falha_fica_com_ponto_de_interrogacao` cobre o ramo `=?` de `medida_da_maquina` (`os.getloadavg` com `OSError` dá `carga=? nucleos=4 cpu=0.50`), com o mutante R6.
- **A5 fechado.** O fragmento descreve o comportamento que entra na develop, e o título do PR não diz mais que espera o trecho do dono.
- **A4** (recomendado) foi cortado pelo autor: segue como cartão nas ideias depois do merge, sem bloquear.
- **Tamanho (H1):** sem mudança de código no delta; o item segue com 25 linhas de código em `hooks/_comum.py` (+25 −1), dentro do teto, um comportamento só.
- **Commit da volta:** 1 (`292aff30`), em Conventional Commits em português, só testes, spec e fragmento.
