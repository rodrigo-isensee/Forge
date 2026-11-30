---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-rele-pr-resto
commit: f82cd495d828cfb9307eba5c8d7acca911783b65
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048, forge-fechar com dry-run sem origin/homolog e o comando sugerido do forge-copia (E14.702; PR #1051), 1ª rodada

Diff `b8a052cd..f82cd495`: `bin/forge-fechar` (o `homolog_dry` do 1c do `--dry-run` e a mensagem da parada da cópia principal), `tests/test_fechar.py` (setUp com a `origin/homolog` local, `sem_homolog_local` e um teste novo), `tests/test_fechar_ci_topo.py`, `tests/test_fechar_gh_versao.py`, `tests/mutantes/v048-fechar-rele-pr-resto.json` (RR1 e RR2) e o fragmento `changelog.d/v048-fechar-rele-pr-resto.md`. Revisor independente: não sou o autor do E14.702.

## Achados
- A1 (recomendado) bin/forge-check:3799 · O `entrega --mutantes` aceitou o log do autor só pela linha `head=` posta à mão; o corpo é de outro pedido (`pedido=v048-catraca-rotulo-so-afrouxa`, rev 968a3c9d512a, RSA1 a RSA10). Conferir que o `pedido=` e o `rev=` do forge-mutante batem com a spec e o head.

## Sondas

## Parecer
**Aprovado** (`R-REVIEW`). Os dois JUNTA que ficaram fora do #997 estão entregues, sem mais nada.

- **Dry-run sem `origin/homolog`** (`bin/forge-fechar:1849` a `:1851`). Antes, a falta da ref virava `ausente` e o `--conferir-ref` saía com o fatal do git. Agora o `|| die` para antes do 1c, com código 1 e o `git fetch origin homolog` que resolve. A saída da atribuição é a da substituição de comando, então a guarda vale. O teste novo prova o ramo: rc 1, a mensagem, o promover sem rodar e nenhum passo 2.
- **Comando sugerido** (`:1947`). A mensagem agora traz `bin/forge-copia clone <pasta> --origem "$(git remote get-url origin)" --d2 --base origin/develop`, que bate com o uso do `forge-copia` (`bin/forge-copia:6`). Rodei esse comando numa pasta sob `/workspaces/.forge-contrib`: rc 0 e "criei o clone D2 destacado em d2e949a4… (de origin/develop)". O escape `\"\$(...)\"` chega literal à mensagem, como o teste afirma.
- **Valor esperado trocado (aviso da catraca no log do autor).** Há duas trocas, e as duas são devidas. Em `CopiaCerta.test_copia_principal_na_branch_para_antes_do_passo_1`, o texto mudou porque o cartão FECHAR-SUGERE-COPIA-CERTA pede essa mudança. Em `test_1c_no_dry_run_que_recusa_para_com_1_e_diz_a_homolog_lida`, o `(ausente)` deu lugar ao sha porque esse caminho deixou de existir.
- **Ambiente dos testes.** O setUp do `AmbienteFechar` agora cria `refs/remotes/origin/homolog`, como num clone real. Os testes que precisam da ausência a apagam (`sem_homolog_local` e os dois de `test_fechar_gh_versao`). Assim nenhum caminho de "homolog ausente" ficou sem teste.
- **Tamanho (H1):** 6 linhas de código mudadas, só em `bin/forge-fechar`, e um comportamento por cartão juntado (os dois cabem num PR, pela decisão de juntar do quadro).
- **Logs do autor (ponto do brief).** O log de pronto (`pronto-e14702.log`) é do pre-push com os afetados, das 08:22 às 08:41. A branch já estava no f82cd495 desde as 07:42 e o log traz o aviso da catraca sobre o teste deste diff, então é coerente com o head. O log de mutação (`mut-e14702.log`) **não é deste pedido**: ver A1. Não bloqueia o patch, porque refiz a mutação no head (abaixo) e o CI está verde. Mesmo assim, a prova da entrega E14.702 era falsa (`R-PROVA`), e o Jarvis deve tratar isso na conferência.

Ferramentas e provas:
- ci: f82cd495d828cfb9307eba5c8d7acca911783b65 verde
- Leitura do CI, `gh pr checks 1051` (runs 46411812204 e 46411812386): suíte 1/5 a 5/5, teto de pulados, instalação, baterias de passos, longas e 3.14, catraca (conferência) e árvore já provada, todos verdes no Revisar-sha. Só a `bateria (espera parecer)` segue pendente, esperando os pareceres.
- Mutantes (`bin/forge-mutante --processos 1`, rev f82cd495d828, spec 7348498644ef): RR1 morreu (`bin/forge-fechar:1851`) e RR2 morreu (`:1947`), rc 0.
- Cobertura de guardas (`bin/forge-mutante --cobertura --base b8a052cd`): rc 0. O `bin/forge-fechar` aparece como "não coberto" porque a ferramenta não modela shell. A única guarda mudada é a `|| die` da `:1851`, coberta pelo RR1. `--conferir --base b8a052cd`: "o trecho de cada spec do diff está no lugar", rc 0.
- `shellcheck bin/forge-fechar`: sem achados.
- Testes do diff: os 3 do 1c em `tests.test_fechar.Fechar`, `tests.test_fechar_ci_topo.CopiaCerta` e `tests.test_fechar_gh_versao`, 15 testes, OK.
