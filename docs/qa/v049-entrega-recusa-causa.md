---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-recusa-causa
commit: e6003ba6cad5e40de3113a196ab259b766f10079
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049-entrega-recusa-causa (E1.1043)

- ci: e6003ba6cad5e40de3113a196ab259b766f10079 pendente: `gh pr checks 1336` no head tem só a `suíte (python 3.12, parte 8/10)` vermelha (e a `bateria` que depende dela); as outras 9 partes, instalação e verificações longas passam. A queda é `tests/test_pre_envio_brief.py:101`, arquivo fora do diff; rodado aqui, `python3 -m unittest tests.test_pre_envio_brief` dá 38 testes OK (instável). A linha vira `verde` quando o CI rodar de novo com o envio dos pareceres.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Recusa diz o campo que falta (Base) | `EntregaDiziACausa.test_brief_sem_base_diz_o_campo` | Base vazia | passou (cai na base 45603a33) |
| Recusa diz o campo que falta (Base-sha) | `test_brief_sem_base_sha_diz_o_campo` | Base-sha vazia | passou (cai na base) |
| Branch que não resolve diz nome e pasta | `test_branch_que_nao_resolve_diz_o_nome_e_a_pasta` | branch inexistente | passou (cai na base) |
| Duas causas juntas | `test_as_duas_causas_juntas` | combinação | passou (erro na base) |
| Nome com controle não vira controle | `test_nome_com_controle_nao_vira_controle_na_saida` | caractere de controle | passou (erro na base) |
| Comparação diz a base procurada e como informar `--base-sha` | `test_base_que_nao_resolve_diz_qual_e_como_informar` | base ausente | passou (cai na base) |
| Worktree de repositório confere como o clone (ataque 4), rc/resultado iguais | `test_worktree_de_um_repositorio_confere_como_o_clone` | worktree | passou (guarda de regressão, passa na base) |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_check_entrega` (FORGE_SUITE_PROCS=1): 25 testes OK; classe `EntregaDiziACausa`: 7 OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho 45603a33 --modulos test_forge_check_entrega` abre com `vermelho: base=45603a339451 head=e6003ba6cad5`; contagem: não prova (passa na base)=19; prova (API ausente)=2; prova (asserção)=4. Os 6 testes de causa provam; o do worktree só guarda regressão.
- Mutantes: `--cobertura --base 45603a33` lista as 6 linhas de guarda mudadas, todas com mutante declarado. `bin/forge-mutante tests/mutantes/v049-entrega-recusa-causa.json`: M1, M2, M3, M4, M5, M7, M6 todos `morreu`, saída 0.
- A base padrão sai sem chamada de escape (`BASE_PADRAO_PROCURADA`), sem peso novo no hook `parecer`; rc, resultado e estado da recusa iguais.
