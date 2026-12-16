---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 4b2b3c5265ca1936bc85148c0be0879852b2325d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 selar-repositorio, revalidação da volta 6 (E1.2555, PR 1558)

Delta e5427caa..4b2b3c52 (`forge-check parecer delta`): `bin/forge-check` (`molde_da_copia_do_parecer`: a cópia e o `git -C` sem `Repositório:` só na forma `FORMA_DE_SHELL["raiz"]`, sem `..`), `tests/test_selo_repositorio.py` (S13, S14, `git -C` com `;`, cópia com `..`), specs de mutantes `-4` (duas mutações realinhadas) e `-5` (uma realinhada, uma nova) e AR-12 em 6. Nada fora disso se relê.

Aprovado no domínio do QA: o achado A1 da volta 5 está resolvido (spec `-4` alinhada à fonte), os 4 testes novos provam por asserção, os 15 mutantes das specs `-4` e `-5` morreram e o brief gerado sem edição passa.

- ci: 4b2b3c5265ca1936bc85148c0be0879852b2325d verde

`gh pr checks 1558`, head `4b2b3c52` (run 49843001203): concluídos e verdes bateria (passos, pareceres, python 3.14, verificações longas, suíte verde falta parecer), suíte 1 a 10, mutação (lista e as 6 specs do diff, `-4` e `-5` inclusas), instalação, teto de pulados, árvore provada, catraca (conferência). Pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cópia do corpo com `;#` reprova | test_s13_copia_com_ponto_e_virgula_e_comentario_reprova | metacaractere de shell na cópia | passou (vermelho na base) |
| Cópia do corpo com `$(...)` reprova | test_s14_copia_com_substituicao_de_comando_reprova | substituição de comando | passou (vermelho na base) |
| `git -C` com `;` sem `Repositório:` reprova | test_git_c_com_ponto_e_virgula_sem_repositorio_reprova_na_funcao | `git -C` só na forma raiz | passou (vermelho na base) |
| Cópia com `..` reprova | test_copia_com_ponto_ponto_reprova_na_funcao | `..` na cópia | passou (vermelho na base) |
| A2, A5, A6, A7, S1, S2, S7 a S9 seguem reprovando; o brief gerado sem edição passa | `tests.test_selo_repositorio.CabecalhoECorpo` (28) e test_gerar_grava_a_linha_e_o_selo_fica_em_dia | grafia do sha, linha canônica | passou (módulo inteiro, H=ok) |
| Toda spec de mutante confere com a fonte (A1 da volta 5) | tests.test_forge_mutante.ConferirTodas.test_toda_spec_do_forge_confere_com_a_fonte_fora_as_pendentes | `de` presente na fonte | passou |

## Provas
- Vermelho antes do verde: `bin/forge-testes --vermelho 6af084272818d8fb7da9ab6f02ff1097c25c4fa8 --modulos tests.test_selo_repositorio`, rodado por mim: `vermelho: base=6af084272818 head=4b2b3c5265ca módulos=test_selo_repositorio (restrito por --modulos)`; os 4 testes novos com `H=ok · B=falha · prova (asserção)`; "contagem: não prova (passa na base)=43; prova (asserção)=4". A base é o código anterior ao delta (6af08427; o e5427caa só muda pareceres).
- Mutantes: `bin/forge-mutante --base e5427caa tests/mutantes/v049-selar-repositorio-4.json tests/mutantes/v049-selar-repositorio-5.json`, rodado por mim: `base=e5427caa98fc mb=e5427caa98fc rev=4b2b3c5265ca`; os 15 mutantes "morreu" (as guardas novas em bin/forge-check:12379, 12380 e 12381). `--cobertura --base e5427caa` lista só as duas specs editadas, sem condição mudada sem mutante; cada linha de guarda do diff tem o seu.
- `python3 -m unittest tests.test_forge.AntiDuplicacao`: 2 testes, OK. `python3 -m unittest tests.test_selo_repositorio.CabecalhoECorpo`: 28 testes, OK.
- Janela de carga: n/a (mudança de regra, sem velocidade nem E2E).
