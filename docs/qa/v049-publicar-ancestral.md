---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-ancestral
commit: 026342417049bd15c5a46dce6607b37cc50c5a2f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 · PR-3a publicar aceita o commit ancestral (PR 1412, E1.1600)

- ci: 026342417049bd15c5a46dce6607b37cc50c5a2f verde

`gh pr checks 1412` no head 02634241 (`headRefOid` conferido, PR em rascunho): todos os checks passam (suíte 1 a 10/10, instalação, árvore já provada, teto de pulados, `bateria (pareceres)`, `catraca (conferência)`); só `bateria (espera parecer)` e `catraca (espera rótulo)` pendem, os que esperam este parecer e o rótulo. A suíte inteira roda só no CI; aqui rodaram só o módulo do pedido, o vermelho e os mutantes.

## Execução
- `python3 -m unittest tests.test_publicar_ancestral`: `Ran 11 tests in 15.507s OK` (11 de 11, nenhum pulado). Repetido com `CI=true GITHUB_ACTIONS=true GH_TOKEN=x GITHUB_REPOSITORY=a/b GIT_DIR=/nonexistent` no ambiente: `Ran 11 tests in 24.042s OK` (AR-4: o teste não herda o ambiente do CI; usa diretório de usuário e repositório temporários, `gh` falso e `git` falso só para o `fetch`).
- AR-5: o `git` falso do teste tem shebang `{sys.executable} -I`; o código de produção do diff não adiciona `python` sem `-I` onde decide.
- Vermelho, `bin/forge-testes --vermelho 711643cdd26e --modulos test_publicar_ancestral`:
```
vermelho: base=711643cdd26e head=026342417049 módulos=test_publicar_ancestral (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, bin/forge_pareceres.py, changelog.d/v049-publicar-ancestral.md, docs/adr/0019-parecer-como-status.md
contagem: não prova (passa na base)=2; prova (asserção)=8; prova (exceção)=1
```
Os 2 que passam na base são guardas que já valiam e continuam valendo: `test_leitura_segue_exigindo_head_igual` (P8: `ler`, `vigentes` e `agregar` recusam head diferente) e `test_publicar_commit_fora_da_historia_recusa` (P6: X fora da história recusa; a recusa já existia, e o mutante PA5 guarda a nova casca `so_pareceres_depois`).
- Mutantes, `bin/forge-mutante tests/mutantes/v049-publicar-ancestral.json` (rc=0, depois de esperar a carga baixar):
```
PA1 · morreu · bin/forge_pareceres.py:150
PA7 · morreu · bin/forge_pareceres.py:150 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
PA2 · morreu · bin/forge_pareceres.py:136
PA3 · morreu · bin/forge-check:3985
PA4 · morreu · bin/forge-check:3983
PA5 · morreu · bin/forge-check:3974
PA6 · morreu · bin/forge_pareceres.py:390
```
- Cobertura contra o diff, `bin/forge-mutante --cobertura --base 711643cdd26e`: as 4 condições mudadas (`forge-check:3974`, `:3983`, `:3985`, `forge_pareceres.py:150`) têm mutante declarado (PA1, PA3, PA4, PA5, PA7); nenhuma linha de guarda sem mutante.

## Critério → teste → resultado
| Critério (ADR 0019 seção 3, CA3; B1) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Parecer em X, head com só commits de parecer depois, passa; status e agregado em X, registro com X (L1) | `test_publicar_depois_de_dois_pareceres_paralelos_passa` | intervalo de 2 pareceres; alvo do status é X, não H | passa; cai sem o `aceito` (PA6, base) |
| Código entre pareceres recusa e nomeia o commit (P1) | `test_publicar_codigo_depois_do_commit_recusa` | commit de código no meio do intervalo; nada gravado | passa; cai sem a guarda (PA3, base) |
| Commit misto parecer mais código recusa (P2) | `test_publicar_commit_misto_recusa` | todos os nomes do commit conferidos | passa; cai na base |
| Merge no intervalo recusa (P3) | `test_publicar_merge_depois_recusa` | merge de branch lateral e da develop | passa; cai na base |
| Aceite ou subpasta de parecer recusa (P4) | `test_publicar_aceite_ou_subpasta_depois_recusa` | só a raiz da pasta; quatro caminhos | passa; cai na base |
| Renomeação de código para pasta de parecer recusa (P5) | `test_publicar_renomeacao_para_pasta_de_parecer_recusa` | `--no-renames`, origem removida | passa; cai na base |
| X fora da história do head, ou head antes de X, recusa (P6) | `test_publicar_commit_fora_da_historia_recusa` | não ancestral; intervalo vazio | passa (guarda herdada; PA5) |
| Head ausente sem rede recusa (P7) | `test_publicar_head_ausente_sem_rede_recusa` | falha fechada, `fetch` tentado, nada gravado | passa; cai na base |
| Head ausente com rede: busca e publica em X | `test_publicar_head_ausente_busca_o_head_e_passa` | `git fetch origin <branch>` (PA4) | passa; cai na base |
| `ler`, `vigentes`, `agregar` exigem head igual (P8) | `test_leitura_segue_exigindo_head_igual` | três leitores recusam head diferente | passa (guarda herdada; PA2, PA7) |
| `aceito` decide o head diferente; PR de outro repositório segue recusado | `test_pr_aberto_aceito_decide_o_head_diferente` | `aceito` falso recusa; verdadeiro passa; cross-repo | passa; cai na base (PA1) |
| Head igual ao `commit:` segue como hoje | `tests.test_forge_pareceres.Publicar` (suíte existente, não alterada) | `aceito` não é chamado com head igual | passa no CI (suíte 1 a 10/10); PA7 a exercita |

L1 e P1 a P5 provam que o publicar não ancora o status em H nem aceita código no intervalo. Segurança é parecer próprio (`R-SEGURANCA`); este parecer não a declara.

## Escopo do diff (base 711643cd, 7 arquivos)
`bin/forge-check` (`fora_de_parecer`, `so_pareceres_depois` como casca dela, `aceito_no_publicar`, a chamada em `cmd_parecer_publicar`), `bin/forge_pareceres.py` (`aceito=None` em `pr_aberto` e `publicar`), `bin/forge-testes` (só a entrada do mapa), a ADR 0019 (seção 3 e CA3), o teste, a spec de mutantes e o fragmento do changelog. Nenhum critério da especificação ficou sem teste.
