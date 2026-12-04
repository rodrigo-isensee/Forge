---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: e22da1dc2fae24d38e02232f899855df1af715d4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049, PR 1162 (espera do pesado pelo relógio), revalidação E1.57

## Achados
- A1 (recomendado) hooks/pesado.py:342 · `bash -c - "bin/forge-mutante x.json"` sai leve: para o bash o `-` sozinho encerra as opções como o `--`, e `texto_do_c` o devolve como o texto (S1). Já escapava antes do diff (o `return j + 1` antigo também lia o `-`); o bloqueio é o A7 da segurança, citado, não refeito.

## Sondas
- S1 · `pesado.pesado('bash -c - "bin/forge-mutante x.json"', pesado.PESADOS_DO_FORGE)` no head e22da1dc (e `bash -c - 'echo hi-dash'` imprime `hi-dash`) · espera: True · obtido: False

## Parecer
Delta lido (`forge-check parecer delta`, intervalo 2fdbab2c..e22da1dc, no domínio: `hooks/pesado.py`, `tests/test_hooks_pesado.py` e os três `tests/mutantes/*.json` tocados). Os três achados da rodada anterior fecham:
- A1 (`+o`): `texto_do_c` aceita `-` e `+` (linha 342); `bash +o posix -c`, `sh +o posix -c`, `+e`, `+O extglob` pesam, e `+c` não liga o texto (linha 348).
- A2 (`-C`): a chamada passa `originais` (linha 366), do mesmo tamanho de `palavras`; `bash -C -c` pesa e `bash -C 'x'` segue leve.
- A3: os mutantes repetidos sumiram; a renumeração (M9 a M18 no `-2.json`) não colide com M1 a M8 do primeiro arquivo, e o PF-M6 de `v048-pesado-fila-real.json` segue a chamada nova.

`texto_do_c` reescrita está correta na gramática que declara: o laço sempre avança (`j += 1` antes de somar argumentos), cada `o`/`O` da curta junta pula uma palavra (`-oO a b`, `-co pipefail`), o `--` só entrega o texto com o `c` antes, e o texto é a primeira palavra que não é opção depois do `c` (`-c -e`, `-c --`), como o bash faz. `--check-hash-based-pycs` entra no conjunto do python. Legível e pequena; cerca de 20 linhas de código no delta, dentro do H1.

Guardas do delta: cada linha de guarda nova tem mutante (M9 a M18 e M5 a M8 reescritos), com teste do ramo de falha por comportamento. Rodei `bin/forge-mutante` nos dois arquivos do item com a carga em 5,95: 18 mortos, 0 sobreviventes, rc=0. Mais de um mutante na mesma linha (349: M7, M13, M17) troca coisas diferentes (`o`/`O`, soma/qualquer), não repete.

Corpo do PR: ainda descreve a volta E1.12 (fala em 8 mutantes, sem `+o`, `-C`, `-c --` nem `--check-hash-based-pycs`). Não bloqueia o review, que lê o código; é passo da integração: o texto é atualizado antes do `gh pr ready`, e o PR segue em rascunho.

Fora do domínio deste parecer: o A7 a A9 da segurança no mesmo head (reprovado) seguram o merge.

- ci: e22da1dc2fae24d38e02232f899855df1af715d4 verde
- suíte: e22da1dc2fae24d38e02232f899855df1af715d4 rc=0 módulos=tests.test_hooks_pesado,tests.test_hooks_volta_corpus,tests.test_forge_pesado,tests.test_pesado_fila,tests.test_pesado_v046
