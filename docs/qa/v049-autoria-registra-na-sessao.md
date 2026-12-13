---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-autoria-registra-na-sessao
commit: c5ee551f6d464c901210823086d7d540848947eb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-13
---
# QA: v049 · autoria registra na cópia do papel (PR 1443, E1.1844)

- ci: c5ee551f6d464c901210823086d7d540848947eb verde

`gh pr checks 1443` no head c5ee551f (depois dele só o commit 8394eb32, parecer de segurança): suíte 1 a 10/10, instalação, árvore já provada, teto de pulados, `bateria (pareceres)`, `(passos)`, `(verificações longas)`, `(python 3.14)`, `(suíte verde, falta parecer)` e `catraca (conferência)` passam. Ficam fora, como o brief manda, `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Escopo
Diff base 506a8c88..c5ee551f: `hooks/conformidade.py` (`clone_liberado`: a worktree de um clone liberado da área, feita por `forge-copia worktree`, também registra), `bin/forge-testes` (módulo novo nas listas), `tests/test_autoria_na_sessao.py` (12 testes), specs de mutantes e fragmento de changelog. A regra de fronteira se mantém: pai direto na área, comum é o `.git` pasta de um filho direto da área, mesmo `origin` da sessão.

## Execução
- Vermelho, `bin/forge-testes --vermelho 506a8c88 --modulos test_autoria_na_sessao`: `vermelho: base=506a8c884987 head=c5ee551f6d46`; `contagem: não prova (passa na base)=11; prova (asserção)=1`; nenhum teste cai no HEAD. O que prova é `AutoriaNaCopiaDoPapel.test_worktree_de_clone_da_area_registra_e_publica` (B=falha). Os 11 restantes são recusas e regressão (devem passar na base também: guardam que a liberação nova não abre o que já era barrado).
- Mutantes: `bin/forge-mutante` recusado pela carga (`o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`), em três tentativas. À mão, na cópia do head, aplicando o `de`/`para` de cada spec e rodando os testes declarados (arquivo restaurado a cada um, árvore limpa ao fim; controle `OK`, 12 testes):
  - AUS1 · morreu (failures=1)
  - AUS2 · morreu (failures=2)
  - AUS3 · morreu (failures=1)
  - AUS4 · morreu (failures=1)
  - 3B-M1 (spec reescrita) · morreu (failures=1)
  - 3B-M12 (spec reescrita) · morreu (failures=1)
  Cobertura da lista contra o diff: as duas linhas de guarda mudadas (`real.parent != area or comum is None` e `comum.parent.parent != area or diretorio_comum(comum.parent) != comum`) têm um mutante por operando (3B-M1, AUS1, AUS2, AUS3, AUS4). Nenhum sobrevive.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Worktree de clone da área registra a autoria e publica sem M9.1 | `test_worktree_de_clone_da_area_registra_e_publica` | worktree filha de clone liberado | passa; cai na base; AUS4 |
| Clone próprio do papel segue registrando | `test_clone_proprio_do_papel_segue_registrando` | regressão | passa |
| Worktree de clone com outro origin não grava | `test_worktree_de_clone_com_outro_origin_nao_grava` | origin da sessão | passa |
| Clone aninhado ou fora da área não grava | `..._aninhado_nao_grava`, `..._fora_da_area_nao_grava`, `test_worktree_do_clone_posta_fora_da_area_nao_grava`, `..._sob_a_casa_fora_da_area_nao_grava` | área (pai direto) | passa; AUS2, 3B-M1 |
| Worktree de repositório nu sob a área não grava | `test_worktree_de_repositorio_nu_sob_a_area_nao_grava` | comum não é `.git` pasta de clone | passa; AUS3 |
| `.git` forjado sem diretório comum não grava nem estoura | `test_copia_com_git_forjado_nao_grava_nem_erra` | `comum is None` | passa; AUS1 |
| Ataques seguem recusados (cópia de outro papel, outro texto, registro à mão) | `AtaquesSeguemRecusados` (3 testes) | permissão | passa |

Sem acessibilidade nem E2E (mudança de hook). Segurança é parecer próprio (`R-SEGURANCA`); este parecer não a declara.
