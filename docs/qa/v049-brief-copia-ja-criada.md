---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-ja-criada
commit: 80fb549287c952b77987224298b4dbc7acdca2cf
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 BRIEF-COPIA-JA-CRIADA (PR 1272, head 80fb5492, E1.674)

- ci: 80fb549287c952b77987224298b4dbc7acdca2cf verde

Diff: `bin/forge-check` (`copia_ja_criada`, `copia_sugerida(reusar)`, linha do brief), 6 testes novos em `BriefCitaACopiaJaCriada`, spec de 8 mutantes e duas specs antigas realinhadas. Sem especificação de UX; as obrigações são as da regra BRIEF-COPIA-JA-CRIADA do pedido.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| cópia do papel, na branch e limpa, sai como "já criada" e não como `-2` | `test_copia_do_papel_na_branch_e_limpa_sai_como_ja_criada` | cópia limpa | passou; vermelho na base |
| a já criada pode ser a de sufixo (a primeira tomada, em outra branch, é pulada) | `test_a_ja_criada_pode_ser_a_de_sufixo` | sequência `-2` | passou; vermelho na base |
| cópia suja não conta | `test_copia_suja_nao_conta` | arquivo novo | passou |
| cópia em outra branch não conta | `test_copia_em_outra_branch_nao_conta` | branch diferente | passou |
| pasta comum dentro de outro repositório na mesma branch não conta | `test_pasta_comum_dentro_de_repositorio_na_branch_nao_conta` | topo do repositório diferente do caminho | passou |
| etapa de parecer não reusa e manda criar o clone de revisão | `test_parecer_nao_reusa_a_copia_e_cria_o_clone_de_revisao` | COPIA-REVISAO | passou |

## Provas
- Vermelho antes do verde: `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho origin/develop --modulos test_forge_copia` · `vermelho: base=b190a739d557 head=80fb549287c9 módulos=test_forge_copia` · `prova (asserção)=2` (os dois testes de caminho feliz caem na base; `contagem: não prova (passa na base)=141`). Os testes de borda negativa passam na base por natureza (a base nunca reusa); quem os prova são os mutantes M1 a M6.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-brief-copia-ja-criada.json` · M1 a M8 `morreu` (linhas 11183, 11186, 11189, 11211, 11216, 11217, 11307, 11309), rc=0, nenhum sobrevivente.
- Cobertura: `bin/forge-mutante --cobertura --base b190a739d557` · as 8 linhas de guarda mudadas têm mutante (M1 a M8), nenhuma sem.
- CI do head: `gh pr checks 1272` · tudo verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam parecer e rótulo; o `catraca` vermelho vem de uma rodada da conferência superada por outra mais nova no mesmo head, e a `catraca (conferência)` mais nova passou.
- Suíte inteira não rodada aqui (vale o CI); as specs antigas realinhadas (`v0478-clone-nome-unico`, `v0481-docs-ok`) passaram na suíte do CI.

## Achados
- A1 (bloqueante) tests/test_forge_copia.py:1057 · Falta a borda de link simbólico: a classe não cria `<branch>-<papel>` como link para a cópia de outro agente; o `realpath` de `copia_ja_criada` (linha 11183) a aceita (A1 da segurança). Sem teste, corrigir não fica provado.
- A2 (bloqueante) tests/test_forge_copia.py:1057 · Falta a borda de origin diferente: clone de outro remoto, na mesma branch e limpo, sai como já criada e nenhum teste cai (A2 da segurança); o origin não é comparado.

Risco conferido: `BriefCitaACopiaJaCriada` herda `BriefSugereACopia` e reexecuta os testes dela (cerca de 14 duplicados, segundos); redundância de custo baixo, não bloqueia.
