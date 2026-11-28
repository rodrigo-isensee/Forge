---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-conferente-git-a-e-atual
commit: 16c1f2b21d81f76dfdde78b866a5290caf193a39
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (CONFERENTE-GIT-A-E-ATUAL, #984, E14.117)

Escopo: 1.ª rodada completa no head `16c1f2b2` contra a `develop` (`0885e4f8`): `hooks/conformidade.py` (`forma_de_leitura_git`), `tests/test_guarda_conferente.py`, `tests/mutantes/v048-conferente-git-a-e-atual.json`, o Q9 realinhado de `tests/mutantes/versao-033-qa.json`, `agents/conferente.md`, `docs/hooks.md` e o fragmento do changelog. Decisão do dono: `melhorias-de-projeto-1103`, DECISÃO DO DONO 2026-11-14 14:04, Q1 ("sim, restrito"); o título do PR traz `[afrouxa-regra: …]`, como a decisão pede.

- CI do head (run 46197938926): vermelho. `suíte (python 3.12, parte 1/5)` e `parte 4/5` falham; partes 2, 3 e 5, passos, python 3.14, verificações longas e instalação verdes; `bateria` e `catraca` esperam parecer e rótulo.
- teste do item: `python3 -m unittest tests.test_guarda_conferente` no head, 28 testes, OK.
- mutantes: M1 a M4 da spec nova e o Q9 realinhado, todos mortos (`bin/forge-mutante --processos 1`); `--cobertura --base 0885e4f8`: rc 0, linhas 1424 e 1429 cobertas; `--conferir --base 0885e4f8`: trechos no lugar.
- tamanho (H1): 9 linhas em `hooks/conformidade.py`; um comportamento; dentro do teto.

## Achados
- A1 (bloqueante) agents/conferente.md:21 · o texto novo leva o agente a 6970 caracteres, acima do teto 6936 de `test_orcamento_instrucao` (suíte 4/5 vermelha no head). Encurte a linha em ao menos 34 caracteres (ex.: `git branch` sem argumento, `--list`, `-r`, `-a`, `--contains`, combinados; `--show-current` só); o teto não sobe.
- A2 (bloqueante) tests/test_conferente_estavel.py:15 · `COMANDOS_SHA` fixa o hash da seção "Comandos permitidos", que o item muda de propósito; `test_secao_identica` falha (suíte 1/5 vermelha). Atualize o hash depois de fechar o texto do A1, com o comentário citando E14.115 e a decisão Q1 de 14/11.

## Sondas
- S1 · python3 -m unittest tests.test_orcamento_instrucao (head 16c1f2b2) · espera: OK · obtido: FAILED, conferente: agente_caracteres = 6970 passa do teto 6936
- S2 · python3 -m unittest tests.test_conferente_estavel (head 16c1f2b2) · espera: OK · obtido: FAILED, test_secao_identica com hash 386ada2e… no lugar de 03a2e78d…

## Parecer
**Reprovado**, só pelo CI vermelho que o próprio diff causa (A1 e A2, ambos reproduzidos localmente); a lógica da guarda está correta e não precisa mudar.

Guarda (`R-CONFORMIDADE`): `--show-current` entra só por igualdade exata da lista de argumentos (`args == ["--show-current"]`), então qualquer palavra junto (`x`, `-D`, `-a`, repetição, `=x`, abreviação) cai na gramática geral, onde `--show-current` não é aceito e recusa. `-a` entra só como palavra exata ao lado de `--list` e `-r`, sem alterar `lista`; padrão sem `--list` (`-a x`) segue recusado pelo `return lista or not padroes`, agrupadas (`-ad`, `-aD`, `-ar`) e `--all` caem no `startswith("-")`. `git worktree` não muda. Nada além das duas leituras da decisão passou: o teste novo cobre 21 formas de escrita ou com argumento junto, e `-a -a` ou `-r -a`, que passam, só listam. Docs (`docs/hooks.md`) e agente coerentes com o código; `-a` saiu, com razão, da lista de "seguem recusados". Commit em Conventional Commits em português.

Volta: só A1 e A2, sem mexer em `hooks/conformidade.py`; os mutantes seguem válidos.
