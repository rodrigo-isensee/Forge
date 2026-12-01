---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-forge-erros
commit: 003a911d28efc1282b218f3ee8459250dc2e2d5f
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (forge-erros, P1 de erros-pela-ferramenta, PR 1075, 1ª rodada, E14.885)

Diff revisado: `7cc653a3..003a911d` (5 commits; `bin/forge_erros.py` novo, 149 linhas; `bin/forge-testes` +1; teste, mutantes, índice, fragmento e `tests/test_reval_delta.py`).

## Verificação
- ci: 003a911d28efc1282b218f3ee8459250dc2e2d5f verde (`gh pr checks 1075`: suíte 1/5 a 5/5, instalação, bateria (passos), bateria (verificações longas), python 3.14, teto de pulados e árvore já provada em `pass`; os de push na develop em `skipping`).
- `python3 -m unittest tests.test_forge_erros`: 21 testes, OK.
- `bin/forge-mutante` nas 7 specs, `--processos 1`: 49 de 49 morreram.
- `bin/forge-mutante --cobertura --base 7cc653a3`: rc 0, toda condição do diff com mutante declarado.
- `bin/forge-check pr v048 --ref HEAD`: classe C (`bin/forge-testes`), sem linha `sem teste:` nem de tamanho; faltam só os pareceres e a conferência de entrega.
- Tamanho (H1): 150 linhas de código (149 + 1), no teto; um comportamento (o leitor das regras 1 e 4).
- Commits em Conventional Commits, em português, um por mudança.

## Achados
- A1 (bloqueante) bin/forge_erros.py:22 · A chave nasce de `arq.stem` (:62) sem restrição, mas `LINHA_DA_RETRO` só aceita `[A-Za-z0-9._-]` antes do `@`: pedido com acento (o forge-check aceita id `[\w.-]+`) nunca casa com a retro e `falta_na_retro` recusa para sempre (S1). Use o mesmo conjunto nos dois lados.
- A2 (recomendado) bin/forge_erros.py:62 · Duas linhas idênticas no mesmo minuto (anotação dupla) dão a mesma chave, contam 2 anotados e as duas viram repetidas na `linha_do_pr_main` (sonda: 2 linhas iguais deram "3 anotados, 3 repetidos"). Dedupe por chave ou documente.
- A3 (recomendado) docs/indice-forge.md:47 · A linha do índice, tirada da 1ª linha da docstring, termina em "o texto"; feche a frase na 1ª linha da docstring de `bin/forge_erros.py`.

## Sondas
- S1 · `docs/pedidos/revisão.md` com `- 2026-11-10 10:00: ERRO-JARVIS: estado: x. Prevenção: y` e retro 1.0.0 com a linha `| revisão@2026-11-10 10:00#e8863711 | estado | jarvis | — | — |` · espera: `falta_na_retro` = [] · obtido: ['erro revisão@2026-11-10 10:00#e8863711: fora da retro (1.0.0)']

## Parecer
Reprovado por A1. O módulo segue o desenho (P1: chave, janela, `falta_na_retro`, `repetidos`, `linha_do_pr_main`), lê sem seguir link, com teto e só arquivo regular, e cada guarda tem mutante que morre. A1 é defeito provado: a ferramenta gera uma chave que ela mesma não consegue ler de volta, e no P4 isso vira recusa de promoção sem saída. A correção é de uma linha (o grupo antes do `@` em `LINHA_DA_RETRO` aceitar o que o `stem` pode ter, por exemplo `[^|\s@]+`, ou recusar com motivo o pedido de nome fora da forma), com teste de pedido de nome acentuado e um mutante. A2 e A3 viram cartão depois do merge.

O parecer de segurança (`docs/security/v048-forge-erros.md`, reprovado) está no remoto; não o refaço. A volta pode juntar os dois achados.
