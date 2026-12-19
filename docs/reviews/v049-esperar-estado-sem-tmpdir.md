---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-estado-sem-tmpdir
commit: 1a076e9355a463545bacdd6d5781302d088b3456
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049 (E1.2689, PR 1580, revalidação da volta 1 da skill esperar-estado sem TMPDIR)

## Parecer
Aprovado. **afrouxamento real: não** (a guarda do arquivo inteiro da rodada anterior voltou, agora mais estrita: nenhum `$TMPDIR` nem `${TMPDIR...}`, e não só os sem recuo).

Delta lido (`forge-check parecer delta`, intervalo e1be4bb1efcb9ce2cb321643e842e44509213314..1a076e9355a463545bacdd6d5781302d088b3456, revalida: sim): no domínio, só `tests/test_forge.py` e `tests/mutantes/tmpdir-com-recuo.json`. Nada fora dele foi relido.

O que confere no delta:
- O achado A1 da rodada anterior (tests/test_forge.py:8292, guarda do arquivo inteiro reduzida a uma linha) está corrigido. `tmpdir_na_esperar` lê a `skills/esperar-estado/SKILL.md` inteira, tira só a frase do envio (linha 39, que descreve a proibição e não manda caminho) e recusa qualquer `\$\{?TMPDIR\b`. A frase é exigida uma vez só (`count == 1`), então mudar o texto dela quebra o teste em vez de abrir brecha.
- Sonda S1 da rodada anterior ficou no corpus como `test_sonda_s1_tmpdir_em_prosa`: a linha em prosa inserida depois da linha 36 dá um achado. O teste prende a posição pela linha 36 (`startswith`), então mexer na skill derruba a sonda de forma visível, sem passar calada.
- Mutante novo em `tests/mutantes/tmpdir-com-recuo.json` (guarda na esperar-estado, linha 36: `$TMPDIR/gh` em prosa no cache do gh) aplicado à mão no head: `test_formas_do_recuo` falha (`Lists differ: ['Cache do `gh` só de leitura (ou `$TMPDIR/gh`) ...'] != []`); revertido. O `bin/forge-mutante` local foi recusado pelo semáforo (load1/nproc 1.00 acima do teto 0.75); o job `mutação (specs do diff) (tests/mutantes/tmpdir-com-recuo.json)` do CI no head passou.
- `python3 -m unittest tests.test_forge.TmpdirComRecuo` no head: 3 testes, OK.
- Commit `1a076e93`: Conventional Commits em português, com o ID da etapa; só teste e spec de mutante, sem código de produção.

- ci: 1a076e9355a463545bacdd6d5781302d088b3456 verde
Run 50191271153 (suíte 10/10, instalação, mutação das specs do diff, passos, verificações longas) e catraca 50191620348 no head, todos pass; só a `bateria (espera parecer)` está pendente, esperando o parecer.
