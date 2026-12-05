---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-pr-texto-rotulo
commit: 6b1f172bb68cb96f741455782f82a8d9c7dbbee2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: catraca pr-texto cruza `Rótulo: sem afrouxamento` com os arquivos protegidos (CATRACA-PR-TEXTO-ROTULO-VS-ARQUIVOS, E1.596, revalidação E1.607)

Escopo: revalidação da volta 1 (E1.589) só no delta (H3, `R-REVIEW`). Revisor diferente do autor. Rodada 1 no head `1d0e1b1e`: reprovado em A1 (a linha do modelo do PR, sem rótulo, dava vermelho no lugar da espera) e A2 (efeito do A1, `catraca (conferência)` vermelho fora das listas de exceção do `bin/forge-check`).

- `forge-check parecer delta docs/reviews/v049-catraca-pr-texto-rotulo.md`: intervalo `1d0e1b1e..6b1f172b`; delta lido: `tests/catraca.py:2271-2296` (`violacoes_do_rotulo_declarado`), `tests/test_catraca.py:2824-2898` (`RotuloDeclaradoNoTextoDoPr`), `tests/mutantes/v049-catraca-pr-texto-rotulo.json` (RD-M4), `tests/mutantes/v049-catraca-pr-texto-rotulo-2.json` (RD-M9 a RD-M13, novo) e o fragmento `changelog.d/v049-catraca-pr-texto-rotulo.md`. O resto da branch já foi lido na rodada 1.
- Testes afetados: `python3 -m unittest tests.test_catraca.RotuloDeclaradoNoTextoDoPr`, 11 testes, OK. Sem suíte nem mutação local (brief E1.607).
- ci: 6b1f172bb68cb96f741455782f82a8d9c7dbbee2 verde

## Parecer
**Aprovado.**

**A1 fechado.** A linha agora reprova só `Rótulo: sem afrouxamento` sem o `real (catraca)` do modelo (lookahead negativo em `tests/catraca.py:2280`). A linha do modelo continua com a espera do passo de regras, que dá amarelo. Sondei a regex depois do NFKC. A linha do modelo, a mesma linha com espaço a mais ou com texto depois do qualificador, e o placeholder do `.github/pull_request_template.md:24` não casam. `RÓTULO: sem afrouxamento` casa. A sonda S1 da rodada 1 virou teste: `test_linha_do_modelo_sem_rotulo_fica_com_a_espera`, mais o terceiro caso de `test_modo_pr_texto_reprova_o_ataque_e_passa_com_o_rotulo` (modelo sem rótulo, rc 0). O RD-M9 tira o qualificador e é morto pelos dois testes.

**A2 fechado.** Era efeito do A1. Com a linha do modelo, a conferência deixa de ficar vermelha, e o vermelho fica só para o texto que contradiz o check. Esse defeito o autor corrige editando o corpo, sem precisar do rótulo. A ordem do dono de 27/11 (vermelho só por defeito) fica respeitada. No head, `catraca (conferência)` passou.

**Defeito novo no delta: nenhum.**
- A normalização (NFKC e tirar os invisíveis) roda depois de tirar o comentário HTML. Se alguém disfarçar o `<!--`, o comentário deixa de ser removido e a linha passa a ser conferida, ou seja, o erro vai para o lado de reprovar mais. A linha precisa começar no início, então um `<` vindo do NFKC não casa.
- A saída do `or ""` está certa: o único chamador (`tests/catraca.py:2636`) passa `os.environ.get("PR_BODY", "")`, que é sempre texto. O `unicodedata` já estava importado.
- As guardas mudadas têm um mutante cada: RD-M4 (comentário), RD-M9 (qualificador), RD-M10 (NFKC), RD-M11 (invisíveis), RD-M12 (marcação no início) e RD-M13 (caixa). Cada `de` aparece uma vez só na fonte. Os testes são de comportamento e passam pela função ou pelo `main`, sem ler texto da fonte. A primeira lista já tinha 8 mutantes, e os novos foram para `-2.json`, como a regra pede.
- O código continua bem dentro do H1, com cerca de 10 linhas a mais. O fragmento de changelog descreve o comportamento novo.

CI do head `6b1f172b`: suíte (10 partes), bateria (passos, pareceres, verificações longas, python 3.14), instalação, teto de pulados, árvore provada e `catraca (conferência)` estão verdes. `catraca`, `catraca (espera rótulo)` e `bateria (espera parecer)` esperam o rótulo do dono e os pareceres; não são defeito do código.
