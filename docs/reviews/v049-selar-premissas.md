---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissas
commit: 80edd027529396116bf02f6ff82a009dabbdb5c6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1255, BRIEF-SELAR-CONFERE-PREMISSAS, revalidação E1.634)

Escopo: revalidação só do delta das voltas 1 e 2, `756a3057..80edd027` (delta lido: `forge-check parecer delta docs/reviews/v049-selar-premissas.md`, no domínio `bin/forge-check`, `changelog.d/v049-selar-premissas.md`, `tests/apoio_volta_unica.py`, `tests/mutantes/v049-selar-premissas.json`, `tests/mutantes/v049-selar-premissas-2.json`, `tests/provas/v0479-corpus-custo.md`, `tests/test_selo_e_entrega.py`; o resto do intervalo são os pareceres da 1.ª rodada, aa2adc05). Volta 1 em 5c3fe66f, volta 2 em 80edd027.

- ci: 80edd027529396116bf02f6ff82a009dabbdb5c6 verde
- CI do head (run 47574255557, headSha 80edd027): suíte partes 1/10 a 10/10 (a 3/10, do corpus, verde), passos, python 3.14, verificações longas, instalação, teto de pulados e árvore provada verdes; `bateria (espera parecer)` pendente, espera este parecer.
- catraca (run 47576753351, headSha 80edd027, conferência verde): o log diz "1 violação(ões) liberada(s) pelo rótulo `afrouxa-regra` do dono (aplicado depois do último push)", a R-CONFORMIDADE de `bin/forge-check`; o rótulo foi aplicado pelo dono às 22:24:50Z (eventos do PR 1255). A premissa do brief ("ainda espera o rótulo") já não vale no head.
- testes afetados rodados aqui, um por vez: `python3 -m unittest tests.test_selo_e_entrega.SelarPremissas` 10 OK; `python3 -m unittest tests.test_citacao_p2` 24 OK. Nenhum mutante rodado (a mutação é do CI).

## Achados
- A4 (recomendado) docs/pedidos/v049.md:270 · o corte H1 (desenho existente e pergunta aberta) diz "ficam para ideia", mas não há ideia registrada no quadro; traga as duas como ideias depois do merge.
- A5 (recomendado) bin/forge-check:10309 · a janela de até 6 palavras depois do verbo ainda dispensa caminho que não é criado: "- abra o PR e confira bin/apps" sai sem bin/apps (sonda local). Falso negativo só (nunca reprova à toa); restringir `abr[ae]` ao objeto com caminho ou encurtar a janela.

## Sondas

## Parecer
Aprovado. Os quatro achados da 1.ª rodada, no delta:

- A1 (bloqueante) fechado: `MEDIDA_DO_CORPUS["interpretador"]` vai a 7151272 (7151732 − 460, run 47546810066), com o bloco de comentário no padrão e a prova "SELAR-PREMISSAS" em `tests/provas/v0479-corpus-custo.md` (+0,015%, alçada do time, subprocessos iguais); a parte 3/10 do head está verde.
- A2 (recomendado) fechado: `LINHA_QUE_CRIA` vira `O_QUE_A_ENTREGA_CRIA`, que tira da linha só o caminho que segue o verbo (o lookbehind impede casar dentro de caminho e no `(novo)`, que segue com o `NOVO` de `caminhos_que_faltam`); `test_palavra_de_criar_so_dispensa_o_caminho_que_a_segue` cobre. Resíduo da janela em A5.
- A3 (recomendado) fechado: `test_copia_de_trabalho_e_tmp_no_entregar_sao_dispensados` com SP-M9 e SP-M10, um por dispensa.
- A4 (recomendado) segue aberto: é cartão depois do merge, fora do código.

Volta 1 (segurança e QA): a `Branch:` passa por `branch_de_trabalho_valida` antes do `gh` e antes das refs (`test_branch_que_vira_opcao_do_gh_so_avisa`, com o `gh` falso gravando o argv e o teste afirmando que `--repo=o/r` não chegou); `PR_NA_PROVA` lê o número depois das opções e na URL `/pull/<n>` (subtestes com `--required`, `-R o/r`, URL e `--watch`; sonda local: `--web 9`, `-w 9`, `-q .x 9` e `1255 --watch` dão o número certo). Tirar o `removeprefix("./")` de `declarado(c)` não muda o veredito: `caminhos_que_faltam` pula o topo `.` e não devolve `./`. Volta 2: SP-M11 a SP-M14 em `v049-selar-premissas-2.json`, um por linha de guarda nova (validação condicional, grupo da URL, Branch validada, filtro da linha `- arquivos:`), cada um com o teste que o mata; SP-M5 a SP-M7 realinhados ao texto novo. Sem defeito novo no delta; o código segue abaixo do teto H1.
