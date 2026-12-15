---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-comando-com-pasta-texto
commit: 4dcb3388e6747f6ac50098911014c62b1752d227
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2402, PR 1537, corte C09)

Escopo completo do diff `92464bcc..4dcb3388` (4 arquivos, 65 linhas, 1 linha de texto em skill e nenhuma de código): o item "Comando numa cópia" em `skills/checagem-do-brief/por-tema.md`, o teste novo `tests/test_brief_comando_com_pasta.py`, a spec `tests/mutantes/v049-comando-com-pasta-texto.json` (2 mutantes) e o fragmento `changelog.d/v049-comando-com-pasta-texto.md`.

## Parecer
Aprovado, sem achados.

1. Pedido (E1.2395): o item diz que o diretório do subagente volta ao início a cada chamada, que `cd` em chamada separada não vale e que o comando leva a pasta nele mesmo, com `-C <cópia>` ou `cd <cópia> && <comando>` na mesma linha. Só texto; a recusa pela ferramenta fica no corte C10, como o PR declara.
2. Desvio do exemplo: a etapa citava a ferramenta de stack como exemplo do `-C`; o texto usa `<ferramenta> -C <cópia>`, como `git -C`. Correto pela ADR 0001 (núcleo sem stack) e `R-NEUTRO`; o teste de neutralidade do núcleo barrou a primeira versão, e o commit `4dcb3388` a corrige. O exemplo segue útil e não perde regra.
3. Duplicação (leitura): nenhuma outra skill, agente ou regra traz a orientação de pasta por chamada; o item não repete mecanismo. Coerente com o item "Cópia nova", que já usa `git -C <destino> status -sb`.
4. Teste: lê só a skill (a etapa pede teste de texto; não há guarda de código no diff). Rodado com `python3 -I` e ambiente limpo: verde no head e vermelho (2 falhas) com o `por-tema.md` da base, então cai antes. O segundo teste prova que tirar qualquer termo invalida a linha.
5. Mutantes de `tests/mutantes/v049-comando-com-pasta-texto.json` (o que tira `-C <cópia>` e o que tira `mesma linha` de `skills/checagem-do-brief/por-tema.md:7`) aplicados à mão: cada um mata os 2 testes; o `bin/forge-mutante` local saiu pelo semáforo de carga (nada executado), e o CI do head traz `mutação (specs do diff)` verde para a spec.
6. Commits: dois, Conventional Commits em português, com a etapa; o fragmento de changelog existe e o `CHANGELOG.md` não foi tocado. Tamanho H1: 1 linha de texto, dentro do teto.
7. PR: traz "Como medir" e "Critério de reversão" (substituído pelo C10), exigidos pela `R-DECISAO` para mudança de processo.

- ci: 4dcb3388e6747f6ac50098911014c62b1752d227 verde
Lido com `gh pr checks 1537` no head: todos concluídos e verdes (suíte 10/10, mutação, instalação, catraca (conferência), teto de pulados), fora `bateria (espera parecer)`, que espera este parecer.
