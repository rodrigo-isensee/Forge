---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hook-cita-trecho
commit: 37bf048ae2b84ffeeea15d1e4dc226e3d0f928d5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1256, recusa do conformidade cita o trecho, E1.639)

Diff contra a `develop` (merge-base d7841adc) no head 37bf048a: 24 arquivos, +462/-88. Código: o trecho do dono 5d5af2b9 em `hooks/_comum.py` e `hooks/conformidade.py` (autoria confirmada pelo dono, fora do teto H1 do time); o resto é teste, specs de mutante, mapa do `bin/forge-testes`, medida do corpus e fragmento do changelog.

- ci: 37bf048ae2b84ffeeea15d1e4dc226e3d0f928d5 verde
- runs 47582512743 e 47582512723, com `headSha` igual ao commit: suíte 1/10 a 10/10, bateria passos, python 3.14, verificações longas, instalação, teto de pulados, catraca conferência e árvore já provada, todos `pass`
- pendentes que não reprovam: `bateria (espera parecer)`, que espera este parecer, e `catraca (espera rótulo)`, que espera o rótulo `afrouxa-regra` dos hooks, decisão do dono, ainda ausente no PR (`labels: []`); o merge exige os dois

## Achados
- A1 (recomendado) hooks/_comum.py:2615 · `palavras_da_entrada` passa o comando inteiro por `findall` e `mascarado` para citar 50 caracteres; no `prazo_vencido` isso roda depois do prazo, fora do vigia. Medido: 1 MB 0,43 s, 5 MB 1,95 s. Cortar antes, sem partir aspas (o corte dentro de `X="a b"` vaza o resto do valor)
- A2 (recomendado) tests/test_hook_conformidade_trecho.py:9 · a docstring diz "Vermelho até o dono aplicar o trecho de hooks/", mas o trecho 5d5af2b9 já está na branch; atualizar o texto
- A3 (recomendado) tests/test_hooks.py:3301 · o nome `test_trecho_so_entra_se_a_linha_inteira_cabe` ficou (a catraca o acompanha pelo nome), mas agora o trecho entra sempre, depois do corte; o comentário explica, o nome engana quem lê só a saída

## Parecer
Aprovado. Checklist:

1. Escopo: toda recusa do `conformidade` passa a citar o trecho numa cauda depois do corte dos 200 caracteres (`citacao`), também fora do comando simples (linha inteira, escrita de arquivo pelo fim do caminho, erro interno, prazo, sessão sem `.forge/versao`, rótulo afrouxa-regra, própria cópia). O `com_trecho` sai, e `mascarado`, `TETO_DO_TRECHO`, `TOKEN_DO_GITHUB`, `INVISIVEIS` e `PALAVRA_DO_CORPO` passam para o `_comum` sem mudar de texto. Nada além disso.
2. Regras: C-A6-1 (invisíveis fora), C-A6-2 (crase vira `'`) e C-A6-3 (motivo e `Corrigir:` nunca cortados) se mantêm, e C-A6-3 fica mais forte, porque a cauda vem depois do corte. Os imports de `conformidade.py` continuam usados (`INVISIVEIS` na linha 4495, `LIMITE_MENSAGEM` na 2749, `unicodedata`). `afrouxa-regra`: o rótulo é do dono (ver acima).
3. Legibilidade: funções pequenas com docstring de contrato; o módulo novo de teste documenta o alcance.
4. Entradas: `palavras_da_entrada` aceita entrada sem forma (None, lista, `tool_input` não dict, campos não str) e devolve vazio. Sondado à mão: `None`, só invisíveis, `GH_TOKEN="a b"`, caminho longo com `ghp_`, todos com a saída esperada. Os caminhos de falha fechada (`falhar_fechado`, `prazo_vencido`, erro do rótulo) só recebem uma cauda e não ganham ramo que libere.
5. Segurança: a máscara é a do HOOK-MSG-SEGMENTO (atribuição `NOME=` e token do GitHub), agora também na linha inteira e no caminho; `--x=1` sai visível de propósito (teste `test_mascara_atribuicao_e_token_e_so_eles`). O alcance da máscara é do parecer do `security-engineer`.
6. Custo: corpus +19125 passos (+0,27%), subprocessos iguais, medido no CI (run 47579489530) e provado em `tests/provas/v0479-corpus-custo.md` ("TRECHO-DO-DONO-CITADO"), dentro da alçada de hooks até +0,5%. O pior caso de entrada enorme está em A1.
7. Testes: `executar_fixture` exige `CAUDA_DO_TRECHO` em toda recusa do `conformidade` (2071 fixtures) e mede os 200 sem a cauda. As 4 fixtures novas e as 8 de `OUTRAS` cobrem cada caminho fora do `Guarda.barrar`, e `stderr_fim` confere o fim exato. Specs `v049-hook-cita-trecho.json` e `-2.json` declaram um mutante por guarda nova (`isinstance`, comando vazio, caminho, teto 50 `<=`, sem trecho); as specs de 034, g4-f1 e perfil-fifo estão alinhadas ao texto novo. Os mutantes rodam no CI (catraca conferência verde).
8. Front: não se aplica.
9. Commits: Conventional Commits em português, um por passo (teste vermelho, trecho do dono, specs, medida); o merge da `develop` está no topo.
10. Sem mecanismo novo: a função `citacao` generaliza o `com_trecho`.
11. Teste de ausência: `stderr_sem` das fixtures de segmento relido, e o texto procurado continua valendo. O `minimo(do_item, 4)` e o teto de `fora` (10 para 11), justificado pela fixture de erro interno, também conferidos.
12. Sem falso de `git`/`gh` novo.
13. Sem flag.

Mapa do `bin/forge-testes`: `test_hook_conformidade_trecho` entra em `FORGE_CHECK` e em `REAPROVEITAM_O_LOTE`, porque reaproveita `Hooks.executar_em_lote`. Mudar o `test_hooks` o roda junto.

Rodado à mão, um por vez, na cópia de revisão: `python3 -m unittest test_hook_conformidade_trecho` (11 OK); `test_hooks.Hooks.test_trecho_so_entra_se_a_linha_inteira_cabe`, `test_hooks.Hooks.test_trecho_nunca_corta_o_motivo_nem_o_corrigir` e `test_hooks.RecusaComFifoNoPerfil` (9 OK). Sem suíte completa nem mutação local (brief E1.639).
