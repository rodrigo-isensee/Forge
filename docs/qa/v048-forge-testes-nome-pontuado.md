---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-nome-pontuado
commit: c4539e3a172373648174db80b8e70f66d578769f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 forge-testes nome pontuado (E14.506, PR 1033, 1ª rodada)

- ci: c4539e3a172373648174db80b8e70f66d578769f verde

`gh pr checks` do head: todos os checks concluídos e verdes (suíte 3.12 partes 1 a 5, python 3.14, passos, instalação, verificações longas, teto de pulados, catraca, catraca (conferência), árvore já provada); `bateria (pareceres)` e `bateria (espera parecer)` passam. Os pulados são só os do push na develop.

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.506: ponto final de frase não faz o módulo citado | test_ponto_final_de_frase_e_comentario_e_docstring_nao_contam (test_n, string com ponto final) | ponto sem identificador depois | passou; cai na base |
| E14.506: comentário e docstring não contam (inclusive docstring depois de comentário, string na lista com comentário no fim) | mesmo teste (test_l, test_m, test_s, test_p) | docstring e comentário contra string de código | passou; cai na base |
| Citação real segue valendo (`tests.test_a.C` em string, `"test_a.C"` em lista) | mesmo teste (test_o, test_p) | nome pontuado no código | passou |
| Texto que o tokenize não lê conta inteiro | test_texto_que_o_tokenize_nao_le_conta_inteiro (TokenError e IndentationError) | fixture quebrada | passou (passa na base: guarda de regressão do recuo, morta pelo M3) |
| Regressão: quem roda o módulo pelo nome entra | test_quem_roda_o_modulo_pelo_nome_entra (existente) | palavra inteira | passou |

## Cenários e resultado real
- test_forge_testes e test_testes_tocados no head: `Ran 213 tests ... OK (skipped=1)` (1114 s, máquina carregada).
- Vermelho, `bin/forge-testes --vermelho 5beee0a5511c59eb7b4cebea3d71989920584e8e --modulos test_forge_testes`, rc=0: `vermelho: base=5beee0a5511c head=c4539e3a1723 módulos=test_forge_testes (restrito por --modulos)`; `revertidos à base: bin/forge-testes, changelog.d/v048-forge-testes-nome-pontuado.md`; `test_ponto_final_de_frase_e_comentario_e_docstring_nao_contam · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=9; prova (asserção)=1`.
- Mutantes, `bin/forge-mutante --processos 2 tests/mutantes/v048-forge-testes-nome-pontuado.json`, rc=0: M1 a M8 `morreu` (linhas 450, 450, 462, 469, 469, 468, 468, 461).
- M8 realinhado, `bin/forge-mutante --processos 2 --ids M8 tests/mutantes/v048-faixa-forge-testes.json`, rc=0: `M8 · morreu · bin/forge-testes:450`.
- Cobertura, `bin/forge-mutante --cobertura --base 5beee0a5511c59eb7b4cebea3d71989920584e8e`: as linhas 450, 461, 468 e 469 mudadas têm mutante declarado; a 462 (fallback do tokenize) tem o M3, também morto. Nenhuma linha de guarda sem mutante.
- Leitura do diff: `so_codigo` conta posições pelo `\n` como o tokenize; docstring só quando a string está sozinha na instrução; o cache por texto não muda o resultado. Sem bordas novas achadas.
