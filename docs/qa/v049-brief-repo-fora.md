---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora
commit: a010f9b0a66081f246bb78d19180d302188cf7a3
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 · E1.1732 (PR 1427, 1ª parte de BRIEF-REPO-DE-CODIGO-FORA-SEM-PUSH-NEM-CLONE)

- ci: a010f9b0a66081f246bb78d19180d302188cf7a3 verde

Diff (3 arquivos, base 9b6240be): `skills/checagem-do-brief/por-tema.md` (+1 item), `tests/test_brief_repo_fora.py`, `changelog.d/v049-brief-repo-fora.md`. Depois de a010f9b0 não há código novo (headRefOid conferido).

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1726: a skill diz que, com código em outro repositório, o brief sai sem push e sem clone e usa a forma local | `test_skill_traz_a_regra_com_os_quatro_termos` | os quatro termos na mesma linha de item | passa |
| a regra fica no lugar certo (ao lado de "Cópia nova") | `test_regra_fica_ao_lado_da_copia_nova` | posição na lista | passa |
| sem a linha (ou sem um termo) a checagem falha | `test_sem_a_linha_a_checagem_falha` | remoção de cada termo | passa |

## Provas
- Neutralidade (R-NEUTRO): a linha nova só cita o Forge e comandos do próprio plugin; sem projeto, stack ou regra de negócio.
- Vermelho antes do verde: `bin/forge-testes --vermelho 9b6240be --modulos test_brief_repo_fora` → `vermelho: base=9b6240bee3c8 head=a010f9b0a660`; reverteu changelog e por-tema.md; os 3 testes passam no HEAD e caem na base (2 asserção, 1 exceção); `contagem: prova (asserção)=2; prova (exceção)=1`.
- Mutação à mão no por-tema.md (maiúsculas em "outro repositório", "sem forge-copia clone", "forma local"): cada uma derrubou o módulo (failures=2, errors=1); 3 de 3 mortos. Árvore restaurada.
- Execução local: `python3 -m unittest tests.test_brief_repo_fora` → 3 testes, OK.
- CI do head: `gh pr checks 1427` com tudo verde (suíte 1/10 a 10/10, instalação, catraca (conferência), teto de pulados, pareceres, passos); só `bateria (espera parecer)` pendente, que espera este parecer.

## Achados
- A1 (recomendado) tests/test_brief_repo_fora.py:35 · `test_sem_a_linha_a_checagem_falha` testa o auxiliar `linha_da_regra` sobre texto adulterado em memória, não a skill; vale pouco além do 1º teste. Fundir ou apagar depois do merge.
