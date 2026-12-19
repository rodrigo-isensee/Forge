---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-worktree-remove-segue-link
commit: 6ae944c1fdc23eac0a42743e588a433eca28264f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 worktree remove segue link (E1.2901, PR 1591, revalidação)

Revalidação só do delta desde o head da 1.ª rodada (`forge-check parecer delta`: `bin/forge-copia`, `bin/forge-testes`, a spec nova de mutantes e `tests/test_forge_copia_worktree_link.py`), mais os dois achados que eu abri: o A1 bloqueante (rmtree da administração pelo caminho depois da abertura) e o A2 (rmtree da cópia pelo caminho depois da conferência do `.lixo`). Afrouxamento real: não (só entram testes, mutantes e uma mensagem de erro; nenhuma guarda sai nem se enfraquece).

- ci: 6ae944c1fdc23eac0a42743e588a433eca28264f verde

Leitura do `gh pr checks 1591` no head: tudo verde (suíte 10 partes, passos, pareceres, python 3.14, instalação, teto de pulados, mutação das specs do diff, inclusive a spec nova), fora `catraca`, `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer ou o rótulo. A suíte inteira não foi rerrodada.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 (1.ª rodada): a administração sai pelo fd de `<comum>/worktrees`, não pelo caminho | `test_worktrees_trocada_por_link_depois_de_aberta_nao_apaga_o_alvo` (troca `worktrees` por link para pasta com `w1/segredo` depois de aberta e antes do rmtree) | link posto depois da abertura | passou; mata o rmtree pelo caminho |
| A2 (1.ª rodada): a cópia sai pelo fd do `.lixo` | `test_lixo_trocado_por_link_depois_de_conferido_nao_apaga_o_alvo` (troca o `.lixo` por link depois do `mesma()`) | `.lixo` trocado depois da conferência | passou; mata o rmtree pelo caminho |
| Review A2: falha ao tirar a administração diz que a worktree já saiu | `test_worktrees_trocada_por_link_na_remocao_nao_apaga_o_alvo` (agora confere a mensagem e que a cópia sumiu) | erro na administração com a cópia já apagada | passou; falha na base anterior |
| Review A1: releitura no `.lixo` segura escrita feita antes da troca de nome | `test_escrita_na_worktree_entre_a_conferencia_e_o_rename_volta_ao_nome` | arquivo escrito entre conferência e rename | passou; mata a releitura trocada |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_copia_worktree_link` no head: 10 testes, OK.
- Mutantes da spec nova (`tests/mutantes/v049-worktree-remove-segue-link-2.json`), um por linha de guarda mudada no delta, conferidos contra o diff: rmtree da administração pelo caminho, rmtree da cópia pelo caminho, `except OSError` trocado por outro tipo, e releitura no `.lixo` sem o arquivo escrito. O `bin/forge-mutante --base` não rodou aqui: o semáforo da máquina recusou (`load1/nproc 1.00` no teto 0.75; a pasta do semáforo não grava no sandbox), então "sem veredito" local. Rodei os 4 à mão, numa cópia do head em `$TMPDIR`, aplicando cada `de`→`para` e o teste declarado: os 4 morreram, nenhum sobrevivente. O CI do head também passou a perna `mutação (specs do diff) (v049-worktree-remove-segue-link-2.json)`.
- Vermelho antes do verde: `bin/forge-testes --vermelho 7dc2311 --modulos test_forge_copia_worktree_link` (a base é o head da 1.ª rodada, que já tem a guarda por fd): `contagem: não prova (passa na base)=9; prova (asserção)=1`. Esperado: os testes novos de A1 e A2 e o da releitura guardam código já correto contra regressão; a prova de que falham sem a guarda são os mutantes acima (cada um cai com o teste declarado). Só o teste da mensagem (review A2) é vermelho na base, e prova por asserção.
- Janela de carga: n/a (sem E2E nem medida de velocidade).

Os dois achados da 1.ª rodada (A1 e A2) estão fechados: os testes novos matam os mutantes que sobreviviam.
