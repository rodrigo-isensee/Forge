---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-teste-pasta-neutra
commit: bbac7cc01b1cc28caac522ffe1e210acb629a6e6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, o teste da pasta neutra não depende da ordem (E900.1338, PR 2036)

## Parecer
**Aprovado.** O teste passa a ler a pasta neutra de uma carga própria do `bin/forge_git.py`, e a ordem dos módulos no processo deixa de mudar o resultado. Nenhuma linha de produção muda. Sem achados.

afrouxamento real: não. As duas asserções de `test_pasta_neutra_fora_do_tmpdir_do_agente` seguem iguais, sobre o mesmo arquivo real, e há um teste a mais. Risco: nenhum controle fica mais fraco.

- ci: bbac7cc01b1cc28caac522ffe1e210acb629a6e6 verde

O job de mutação da spec `tests/mutantes/v052-teste-pasta-neutra.json` passou no mesmo run (52853528311).

### O que foi conferido
| Pergunta | Execução | Resultado |
|---|---|---|
| O teste novo e a conferência passam? | os dois, no head | verdes |
| O teste novo cai com a leitura antiga? | cópia descartável com `NEUTRA_REAL = forge_git.PASTA_NEUTRA` | cai, na asserção do TMPDIR |
| A conferência ainda reprova a pasta neutra dentro do TMPDIR? | cópia descartável com o mutante da spec aplicado à mão em `bin/forge_git.py:24` | cai, na mesma asserção |
| Convive com o `test_autoria_clone` no mesmo processo? | `python3 -m unittest -q tests.test_autoria_clone tests.test_forge_git` | 55 testes verdes |

Com a leitura antiga, a conferência sozinha continua verde: o defeito só aparece quando outro teste importa o módulo antes, e é essa ordem que o `OrdemDosModulos` repete num processo à parte.

A carga própria usa o nome `forge_git_neutra_real`, então não troca o `forge_git` que os outros testes do processo usam. O valor vem do HOME no momento em que o `test_forge_git` é importado, antes dos patches de cada teste.

A suíte inteira é a do CI; não rodou aqui.
