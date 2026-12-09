---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-temp-fora-da-copia
commit: 7e64b338c4e1d58e89ad70f6c50523184f73624e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 TESTE-TEMPORARIOS-NA-RAIZ-DA-COPIA (E1.1100, PR 1349)

- ci: 7e64b338c4e1d58e89ad70f6c50523184f73624e verde

## Achados
- A1 (recomendado) tests/modelo_git.py:29 · com /tmp e /var/tmp sem escrita (sandbox), o último recurso é a pasta acima da cópia (wt/, compartilhada): processo morto deixa forge-hook-* lá, fora do git status e sem quem limpe (937 pastas, 160 MB, numa rodada morta por teto; apaguei).
- A2 (recomendado) tests/test_forge.py:7428 · com TMPDIR na raiz da cópia ainda falham testes de mkdtemp sem dir= (forge-cam-, forge-caminhos-), fora do delta (as ~74 chamadas restantes): o passo seguinte do cartão deve cobri-las.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Medida de pronto: TMPDIR na raiz, nada na raiz | test_modelos_e_pasta_temporaria_fora_da_raiz (processo real com TMPDIR=raiz) | TMPDIR = raiz | passou; vermelho na base (asserção) |
| A1 TMPDIR na raiz cai fora | test_a1 | raiz exata | passou; vermelho (API ausente) |
| A2 subpasta da cópia | test_a2 | subpasta | passou; vermelho (API ausente) |
| A3 TMPDIR fora é respeitado | test_a3 | fora da cópia | passou |
| A4 atalho simbólico para a cópia | test_a4 | caminho resolvido | passou |
| Base sem escrita, sem base válida, último recurso | test_base_sem_escrita_e_pulada, test_sem_base_valida_falha_com_motivo, test_pasta_acima_da_copia_e_o_ultimo_recurso | sem escrita, raiz em / | passou |
| 12 chamadas passam pela base | test_chamadas_dos_modulos_tocados_passam_pela_base (AST, mínimo 12) | prefixo sem dir= | passou; vermelho na base (asserção) |

## Cenários e resultado real
- Novo módulo: `python3 -m unittest tests.test_teste_temp_fora_da_copia`: 9 testes, OK.
- Vermelho: `forge-testes --vermelho origin/develop --modulos test_teste_temp_fora_da_copia`: `vermelho: base=9fb03eb394eb head=7e64b338c4e1`; prova (API ausente)=7, prova (asserção)=2, nenhum cai no HEAD.
- Mutantes: `forge-mutante tests/mutantes/v049-teste-temp-fora-da-copia.json`: M1 a M8 todos `morreu` (M6 com `(erro)` do teste declarado, que passa sem o mutante). `--cobertura --base 9fb03eb394eb`: linhas 29 e 31 cobertas; todas as linhas de guarda do diff têm mutante.
- Medida de pronto real (FORGE_SUITE_PROCS=1, TMPDIR=raiz da cópia): `tests.test_hooks.Hooks` 145 testes, OK (6 puladas); `git status --short` vazio depois. `tests.test_forge` com TMPDIR=raiz: o `git status` também fica vazio, mas 66 testes caem por mkdtemp fora do delta (A2; mesma causa na base).
- `tests.test_hooks` inteiro com TMPDIR=raiz sob carga 13 estourou o prazo; as quedas vistas vêm das classes com mkdtemp não migrado, não do delta.
- Pasta acima da cópia como último recurso: não suja outro repositório (wt/ não é repositório) e os testes de controle de `Hooks` passam nela; o custo é o A1.
- CI do head: `gh pr checks 1349` verde, exceto `bateria (espera parecer)`, que espera este parecer.
