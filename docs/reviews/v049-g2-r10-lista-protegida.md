---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r10-lista-protegida
commit: e5ad31778ed80b71f54a5018440cc38b74450de4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-11
---
# Review: v049 (E1.1553, PR 1403, G2 R10), revalidação

A rodada 1 (938c2b81) reprovou no 4d097b4b pelo A1. Esta rodada lê só o delta (`forge-check parecer delta`): `4d097b4b..e5ad3177`, no domínio `bin/forge-fechar`, `tests/mutantes/v0481-f1p2-c3-4.json`, `tests/mutantes/v049-g2-r10-lista-protegida.json`, `tests/test_catraca.py` e `tests/test_fechar_agregado.py`.

- ci: e5ad31778ed80b71f54a5018440cc38b74450de4 verde
- CI do head: runs 48816084412 (Catraca) e 48815939267 (CI) com `success` no e5ad3177; as 10 partes da suíte, a instalação e a bateria verdes; `bateria (espera parecer)` pendente, à espera deste parecer.
- D2 conferido na rodada 1; o delta não toca `.github/pareceres-lista-fechada.json`.

## A1 (rodada 1): resolvido
Saída (b): o passo 3b lê `LISTA_FECHADA` de `${eu%/*}/forge_pareceres.py` pela árvore sintática (`python3 -I`, sem importar o módulo) e para com `die` antes do merge sem a constante; o caminho literal saiu do `forge-fechar` (`tests/test_fechar.py:831` verde no CI). `eu` é o caminho resolvido do script (linha 332), então o módulo lido é o da mesma fábrica. `shellcheck bin/forge-fechar` limpo.

## Fora do escopo do brief
Exigido pelo A1 e declarado no corpo do PR: `bin/forge-fechar` (+11 -2, o conserto); `tests/test_fechar_agregado.py` (teste de comportamento do ramo de falha novo); `tests/mutantes/v049-g2-r10-lista-protegida.json` (um mutante por guarda nova); `tests/mutantes/v0481-f1p2-c3-4.json` (o mutante da guarda do 3b acompanha a linha mudada, senão o `de` não casaria); `tests/test_catraca.py` T8 (deixa de ler o literal do script e passa a afirmar a leitura do leitor único).

## Mutantes (à mão: o `forge-mutante` recusou pela carga, load1/nproc 1.00 no teto 0.75)
Cada `de` casa uma vez no head; aplicado, rodado o teste declarado e revertido.
- `bin/forge-fechar:2474`, o ramo que só lê o caminho no fechamento para a develop (`if false`, em `tests/mutantes/v049-g2-r10-lista-protegida.json`): `test_sem_a_lista_o_passo_nem_roda` FAILED, morre (com o caminho vazio, `cat-file -e "$base_2b:"` acha a árvore e o 3b rodaria sem a lista).
- `bin/forge-fechar:2479`, o `die` sem a constante no leitor único (`|| :`, mesmo arquivo): `test_d3_sem_lista_fechada_no_leitor_unico_para_antes_do_merge` FAILED, morre.
- `bin/forge-fechar:2481`, o 3b só com a lista na develop do servidor (`&& :`, em `tests/mutantes/v0481-f1p2-c3-4.json`): `test_sem_a_lista_o_passo_nem_roda` FAILED, morre.
- Afetados: `tests.test_fechar_agregado`, `tests.test_catraca.ListaFechadaAtaquesDaSeguranca` e `tests.test_fechar.Fechar.test_lista_de_controles_vem_da_catraca_e_nao_e_copiada_no_script`: 15 testes OK.

## Parecer
Aprovado no e5ad3177. O delta faz só o conserto do A1, pela saída (b), com a guarda nova testada pelo ramo de falha e um mutante declarado por linha de guarda.
