---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-orfa
commit: a9b9943327128090d1f3d0a6e3982a0bf214fb58
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.786, PR 1289, FECHAR-TRAVA-ORFA-NO-FATAL)

## Achados
- A1 (bloqueante) bin/forge-fechar:583 · o `fim` manda TERM ao filho do em_fundo (`:579`) e apaga a trava sem esperar; o filho `--trazida` (`:1432`) num comando em 1.º plano (gh pr merge) segue vivo e sem trava. Defeito provado pela S1 da segurança (E1.788, A1); correção: `wait` do filho antes do `rm`.
- A2 (recomendado) tests/test_fechar_trava_pr.py:165 · o teste do 2b prende o filho só no forge-check (que o próprio em_fundo do filho corta); prenda-o num comando em 1.º plano e afirme a trava presente enquanto o filho vive, no formato da S1.

## Parecer
Reprovado no a9b99433.

O que está certo: o `em_fundo` repete o padrão do `dormir` (filho em segundo plano, `wait` interrompível pelo trap, `dorme_pid` zerado), devolve o código do filho, e as duas chamadas trocadas (passo 1 e recomeço do 2b) mantêm o `|| die`/`|| rc=$?` de antes. O `env ... bash` em segundo plano conserva o `$PPID` do filho igual ao `$$` do pai, e a herança da trava no `--trazida` (`:2222`) segue valendo. Mudança pequena (13 linhas de código), um comportamento, comentário de contrato no cabeçalho, fragmento do changelog e 5 mutantes declarados, um por guarda mudada.

A1: o item tira a espera pelo filho na saída por sinal, mas o `fim` não a recoloca antes de soltar a trava. Com o filho do 2b dentro de um comando em primeiro plano, o TERM que o `fim` manda fica pendente nele até o comando acabar; a trava já foi apagada, outra rodada pode tomá-la e o `mesclado` que o filho gravaria se perde. Na base a trava ficava (S2 da segurança). Li o mesmo caminho no diff antes de ler o parecer de segurança; cito a sonda dela sem refazê-la (R-REVIEW). Sugestão: em `fim`, depois do `kill`, `wait "$dorme_pid" 2>/dev/null || true` antes do `rm -f "$trava"`; o filho tem trap de TERM, então a espera é limitada ao comando em curso, que é o que a trava protege.

A2: os testes novos provam o sinal com o filho preso no `forge-check` (o passo 1 e o `pr` do recomeço), mas não o caso do A1, e por isso ficaram verdes com o defeito presente. Vem junto da correção do A1.

Verificações:
- ci: a9b9943327128090d1f3d0a6e3982a0bf214fb58 verde (`gh pr checks 1289`: todos `pass` fora `bateria (espera parecer)`, pendente do parecer; suíte 1/10 a 10/10, passos, verificações longas, instalação e catraca verdes).
- `python3 -m unittest tests.test_fechar_trava_pr`: 18 testes, OK (FORGE_SUITE_PROCS=1).
- `bin/forge-mutante tests/mutantes/v049-fechar-trava-orfa.json --processos 1`: M1 a M5 morreram (`:622`, `:624`, `:625`, `:2371`, `:1432`).
- `bin/forge-mutante --cobertura --base 083fb382`: `não coberto: bin/forge-fechar` (shell, fora do analisador; as guardas mudadas têm mutante declarado).
- `shellcheck bin/forge-fechar`: sem saída.
