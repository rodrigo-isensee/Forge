---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora
commit: d7e81eeb61e35dc5833e53267ae06c4c30f9981c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 · E1.1735, revalidação da volta 1 (PR 1427, 1ª parte de BRIEF-REPO-DE-CODIGO-FORA-SEM-PUSH-NEM-CLONE)

- ci: d7e81eeb61e35dc5833e53267ae06c4c30f9981c verde

Delta a010f9b0..d7e81eeb (3 arquivos: `skills/checagem-do-brief/por-tema.md`, `tests/test_brief_repo_fora.py`, `changelog.d/v049-brief-repo-fora.md`). `gh pr view 1427 --json headRefOid` = d7e81eeb; depois de a010f9b0 só pareceres e o commit da volta. A regra deixa de dizer "que não o Forge" e passa a "num repositório diferente do que guarda o pedido e os briefs", e a worktree ganha `<base>`.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1726: a skill traz a regra com os quatro termos | `test_skill_traz_a_regra_com_os_quatro_termos` | cada termo | passa |
| gatilho é o repositório de controle, não o Forge (R-NEUTRO: vale em todo projeto) | `test_gatilho_e_o_repositorio_de_controle_nao_o_forge` | "que não o Forge" ausente | passa |
| a worktree diz a base | `test_worktree_diz_a_base` | `<destino> <base>` | passa |
| a regra fica ao lado de "Cópia nova" | `test_regra_fica_ao_lado_da_copia_nova` | posição | passa |
| sem a linha a checagem falha | `test_sem_a_linha_a_checagem_falha` | remoção de termo | passa |

## Provas
- Neutralidade (R-NEUTRO): a regra não cita projeto nem stack; só "repositório de controle do pedido", `git worktree add` e `forge-copia`.
- Execução: `python3 -m unittest tests.test_brief_repo_fora` → 5 testes, OK.
- Vermelho: `bin/forge-testes --vermelho 9b6240be --modulos test_brief_repo_fora` → `vermelho: base=9b6240bee3c8 head=d7e81eeb61e3`; os 5 caem na base; `contagem: prova (asserção)=4; prova (exceção)=1`.
- Mutação à mão no por-tema.md: voltar a "que não o Forge" → falha (failures=1); tirar `<base>` → falha (failures=1); 2 de 2 mortos, árvore restaurada.
- CI do head: o run 49065720041 é do sha d7e81eeb; `gh pr checks 1427` verde (suíte 1/10 a 10/10, instalação, catraca (conferência), teto de pulados, pareceres, passos); só `bateria (espera parecer)` pendente, que espera este parecer.
- `forge-check parecer delta` avisou "desatualizado" só porque o parecer anterior era do a010f9b0; este o substitui.

## Achados
- A1 (recomendado) tests/test_brief_repo_fora.py:43 · `test_sem_a_linha_a_checagem_falha` testa o auxiliar `linha_da_regra` sobre texto adulterado em memória, não a skill; fundir ou apagar depois do merge.
