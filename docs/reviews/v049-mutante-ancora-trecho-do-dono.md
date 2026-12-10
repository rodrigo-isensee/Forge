---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-ancora-trecho-do-dono
commit: 4d56eeafe43b246caf7b1d2ec4bdc61651e65e79
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-09
---
# Review: v049 (E1.1141, PR 1356, MUTANTE-SPEC-ANTIGA-ANCORA-FORA-DA-FONTE, trecho do dono), volta 1

- ci: 4d56eeafe43b246caf7b1d2ec4bdc61651e65e79 verde

## Parecer
Aprovado no head 4d56eeaf. Revalidação (H3, R-REVIEW): li só o delta de `forge-check parecer delta` (5cba56a2..4d56eeaf, no domínio: `bin/forge-mutante`, o fragmento do changelog, `tests/mutantes/v049-mutante-ancora-trecho-do-dono-2.json` e `tests/test_forge_mutante.py`).

- A1 do review anterior (gravação antes de validar o caminho) fechou: `caminho_na_copia` (`bin/forge-mutante:1010`) roda antes do `mkdir` e do `write_bytes` em `aplicar_trecho` e recusa com ValueError (saída 2) controle, absoluto, parte `..`, `.` ou vazia e destino que o `resolve()` leva para fora da cópia.
- A2 da segurança (nome com TAB partido) fechou: `nomes_do_numstat` (`bin/forge-mutante:1005`) pega o terceiro campo inteiro do registro do `--numstat -z`; o nome com TAB cai na guarda de controle.
- Sondas de novo, em pasta descartável minha (scratchpad `tech-lead-634`), sem `--rev`, com o espelho do alvo na árvore: S1 (absoluto) rc 2, alvo intacto (`ORIGINAL`); S2 (`../fora/novo/z.py`) rc 2, nenhuma pasta `fora` criada; S3 (arquivo novo `x<TAB>/<abs>/v3.py`) rc 2 com "caractere de controle", alvo intacto.
- Outro caminho de escrita fora da cópia: não achei. Sondas extras, todas rc 2 sem efeito fora do tmp: renomeação (o numstat dá só o nome novo; o apply falha), `.git/config` (grava só na cópia e o apply recusa), `sub/.git/x` (`invalid path`), link seguido de arquivo sob ele (`beyond a symbolic link`), nome não UTF-8 (UnicodeDecodeError é ValueError). Na cópia não há link no momento da gravação: o laço grava tudo antes do `git apply` e o segundo passe não tem saída no stdout.
- Mutantes do `-2.json` (as quatro guardas novas: controle, absoluto/`..`/fora, terceiro campo do numstat, registro vazio): todos morreram. A máquina estava acima do teto de carga (o `forge-mutante` recusou, rc 3 do semáforo); apliquei cada troca `de`→`para` numa cópia descartável e rodei só os testes declarados, um processo.
- Testes: os 12 de `ConferirTrechoDoDono` passaram um a um (`FORGE_SUITE_PROCS=1`), os três novos inclusive; eles afirmam rc 2, stdout vazio e o alvo intacto, comportamento e não texto da fonte.
- Afrouxa regra? Não: o delta só acrescenta recusas e testes; nenhum invariante tocado.
- Tamanho: +20 -5 no delta; o item segue dentro do H1, um comportamento.
- CI: run 48262384227 do 4d56eeaf todo verde (suíte 10/10, instalação, verificações longas, teto de pulados).
