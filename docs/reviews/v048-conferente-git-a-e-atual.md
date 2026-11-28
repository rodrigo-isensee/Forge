---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-conferente-git-a-e-atual
commit: ce09e6baf0775ea0ca475bd2894301a48538cfe9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (CONFERENTE-GIT-A-E-ATUAL, #984, E14.121)

Escopo: revalidação só do delta da volta 1, `16c1f2b2..ce09e6ba` (delta lido: `forge-check parecer delta docs/reviews/v048-conferente-git-a-e-atual.md`, que mostra `agents/conferente.md:21` e `tests/test_conferente_estavel.py:15`; o resto do delta são os três pareceres da 1.ª rodada). `hooks/conformidade.py` não muda no delta (`git diff --quiet 16c1f2b2..ce09e6ba -- hooks/`).

- ci: ce09e6baf0775ea0ca475bd2894301a48538cfe9 verde
- CI do head (run 46199311162, headSha ce09e6ba): partes 1/5 a 5/5 da suíte, passos, python 3.14, verificações longas, instalação, teto de pulados e catraca (conferência) verdes; `bateria (pareceres)` e `bateria` esperam os pareceres.
- teste do item: `python3 -m unittest tests.test_orcamento_instrucao tests.test_conferente_estavel tests.test_guarda_conferente` no head, ambiente limpo: 43 testes, OK.
- tamanho: `agents/conferente.md` com 6935 caracteres, abaixo do teto 6936, que não subiu.

## Achados
- A1 (recomendado) agents/conferente.md:21 · a linha encurtada cita `--contains` sem `<commit>`, mas o hook exige o valor (`forma_de_leitura_git`: `--contains` sozinho recusa) e omite que o padrão só vale com `--list`; falha fechado, sem abrir escrita. Cartão: devolver `<commit>` quando houver folga no teto.

## Parecer
**Aprovado.** A1 da 1.ª rodada resolvido: a linha 21 caiu de 6970 para 6935 caracteres sem mexer no teto. O texto novo segue dentro do que o hook aceita: sem argumento, `--list`, `-r`, `-a`, `--contains` combinados, e `--show-current` só sozinho (`args == ["--show-current"]`); nada do texto descreve forma que o hook trate como escrita. A única perda é de precisão (A1 recomendado acima), no sentido seguro. A2 da 1.ª rodada resolvido: `COMANDOS_SHA` bate com a seção nova (`test_secao_identica` OK, parte 1/5 verde) e o comentário cita E14.115 e a decisão Q1 de 14/11. Commit em Conventional Commits em português.
