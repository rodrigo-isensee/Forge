---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-limpar-worktree
commit: ac4892b422032f72ef641bcc1a6cecfc4b91d4c5
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-19
---
# QA: v049-copia-limpar-worktree (E1.2951, PR 1600, corte 1 do WORKTREE-REMOVE-LIMPAR-E-FECHAR)

Reprovado por um único motivo, de processo e não de comportamento: o check exigido `catraca (conferência)` está vermelho no head por R-QA (guarda removida sem mutante). O comportamento do `forge-copia limpar` passou em tudo que rodei.

## Achados
- A1 (bloqueante) bin/forge-copia:675 · R-QA: a guarda `git worktree remove ... .returncode` da base foi apagada sem mutante declarado; `catraca (conferência)` vermelho no head. Declare mutante para a substituta, isente com motivo ou use `[afrouxa-regra: R-QA]`. Provado no log do CI e em `forge-mutante --cobertura`.

## Julgamento pedido no brief
- `bin/forge-testes`: só o registro do módulo novo (`test_forge_copia_limpar_worktree`) na lista do `forge-check` e no MAPA do `bin/forge-copia`. Nada removido nem afrouxado; a suíte do CI passou (partes 1 a 10).
- `tests/test_testes_tocados.py`: só o módulo novo no mapa esperado de `bin/forge-copia`, na mesma ordem. Sem perda.
- Realinhamento da spec `tests/mutantes/v0479-limpeza-fim-item-2.json` (guardas do limpar na worktree e na falha de saída): a troca é do texto-alvo, que deixou de existir com a guarda antiga. Os mesmos testes declarados matam os mutantes e a saída do forge-mutante nela é rc=0 (8 de 8 mortos). Não enfraquece.
- afrouxamento real: não.

## Critério → teste → resultado
Não há especificação UX nem `CA-n` neste pedido; as obrigações são as do cartão (E1.2949), tiradas do texto do item.
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Worktree sai sem `git worktree remove` nem `prune`; administração sai; branch fica; `.lixo` vazio | test_sai_pelo_fd_sem_git_worktree_remove_nem_prune | argv de todo subprocess | passou |
| Link trocado entre a conferência e a remoção: alvo intacto, volta ao nome, sai 1 | test_copia_trocada_por_link_entre_a_conferencia_e_a_remocao_volta_ao_nome | inode movido diferente do conferido | passou |
| Nome tomado no retorno: fica no `.lixo` como `fica-` | test_copia_trocada_que_nao_volta_ao_nome_fica_no_lixo_como_fica | falha ao voltar | passou |
| Link trocado durante o rmtree: alvo intacto, sai 1 | test_link_trocado_durante_o_rmtree_nao_apaga_o_alvo | subpasta vira link no meio do rmtree | passou |
| Administração que não aponta para a worktree: fica | test_administracao_que_nao_aponta_para_ela_fica | gitdir divergente | passou |
| Worktree travada: fica, 1 | test_travada_fica | arquivo `locked` | passou |
| `.lixo` que é link: fica, alvo intacto | test_lixo_que_e_link_fica_e_o_alvo_tambem | pasta destino é link | passou |
| Cópia some antes de apagar: recusa, 2 | test_copia_que_some_antes_de_apagar_e_recusada | lstat falha | passou |
| Regressão do limpar existente (travada, PR fechado) | tests.test_forge_copia (Limpar) | n/a | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_copia_limpar_worktree tests.test_forge_copia`: 178 testes, OK (PQ-2 do brief, rc=0 no head ac4892b4).
- Vermelho antes do verde (`bin/forge-testes --vermelho dd93e13f1457f6d8df2130c3a25dc02c361a9b7c --modulos test_forge_copia_limpar_worktree`): `vermelho: base=dd93e13f1457 head=ac4892b42203`, revertidos à base `bin/forge-copia`, `bin/forge-testes` e o fragmento do changelog; os 8 testes `H=ok · B=falha · prova (asserção)`; `contagem: prova (asserção)=8`.
- Mutantes (`bin/forge-mutante tests/mutantes/v049-copia-limpar-worktree.json`, rev ac4892b42203): 7 de 7 mortos (linhas 670, 678, 702, 704, 706, 714, 718 do `bin/forge-copia`); 4 deles com `(erro)` sob o mutante, com o controle verde (vale como morte).
- Mutantes da spec realinhada (`tests/mutantes/v0479-limpeza-fim-item-2.json`): 8 de 8 mortos, rc=0.
- Cobertura (`bin/forge-mutante --cobertura --base dd93e13f1457f6d8df2130c3a25dc02c361a9b7c`): a única linha sem cobertura é `apagada · bin/forge-copia:670(base)`, a que origina o A1. As demais, cobertas.
- CI no head ac4892b4 (`gh pr checks 1600`): suíte 1 a 10 verde, mutação das specs do diff verde, `bateria (pareceres)` verde; `catraca (conferência)` vermelho pelo R-QA do A1 e `bateria (espera parecer)` pendente (aguarda este parecer). Por isso não gravo linha `ci:` verde.
- Janela de carga: não se aplica (sem E2E nem medida de velocidade); a rodada de mutantes viu load1/nproc 0.00.
- Acessibilidade e E2E de navegador: não se aplicam (CLI).
- Rodar o A1: a correção é do autor (`tech-lead`); como o diff só muda teste de spec e declaração, o reteste é `forge-check parecer delta` e `forge-mutante --cobertura` sem linha `apagada`, com a conferência da catraca verde.
