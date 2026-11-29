---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-contador-por-dia
commit: c7a0e7140ca0140be0f87defe1c21e0756c974ba
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.269, PR 999, 1ª rodada)

Head revisado `c7a0e714` (base `62d6f42f`): `bin/forge-contador --por-dia [--desde]`, testes `RitmoPorDia` e as duas specs de mutantes. CI do head: todos os checks verdes (`gh pr checks`, run 46244997148); os 10 testes `RitmoPorDia` passam aqui. Os dois requisitos do brief para este item falham nas sondas.

## Gatilhos
Gatilhos: entrada externa impressa no terminal (assunto de commit), argumento repassado ao git (`--ref`)

## Achados
- A1 (bloqueante) bin/forge-contador:93 · com --desde, --ref vai cru ao git log: --ref=--output=<arquivo> trunca e grava o arquivo e sai 0 (S1). Recusar ref que começa com "-" no main (p.error, sai 2) ou passar --end-of-options antes dela, e teste de abuso
- A2 (bloqueante) bin/forge-contador:104 · a linha fora: imprime o assunto do commit cru: ESC, BEL, CR e outros controles chegam ao terminal (S2). Trocar todo caractere de controle (C0, DEL, C1) por escape visível, ex. repr sem aspas ou \xNN, e teste com ESC e CR no assunto

## Sondas
- S1 · forge-contador --raiz . --ref=--output=/tmp/claude-0/sonda-sec/injetado --por-dia --desde 2020-01-01 · espera: sai 2, nenhum arquivo criado · obtido: rc=0, arquivo injetado criado com a saída do git log
- S2 · commit com assunto printf 'y \033[31mred' e forge-contador --ref develop --por-dia · espera: fora: com o ESC escapado · obtido: fora: 0f81f37 y 033[31mred com o byte 033 cru (od -c)

## Detalhe dos achados
**A1.** Evidência: `bin/forge-contador:90-91` (com `--desde`, `marca` é `None` e a ref é o único positional de `git log`), `bin/forge-contador:188` (`a.ref` aceito sem validação). Sem `--desde`, `ultima_marca` (`:60`) falha antes (`--merged` consome a ref como valor), por isso o caminho antigo e o sem `--desde` saem 2; com `--desde` o git a lê como opção. Caminho de ataque: quem monta a chamada (agente que copia uma ref de brief, pedido ou nome de branch alheia) faz o git criar ou sobrescrever qualquer arquivo gravável pelo usuário (`--output`), ou mudar o que é contado (`--all`, `--author`), com saída 0 e contagem enganosa. Severidade: média (local, mas sobrescreve arquivo e é requisito expresso do item). Correção mínima: no `main`, `if a.ref and a.ref.startswith("-"): p.error(...)` (cobre todos os subcomandos, não só `--por-dia`), ou `--end-of-options` antes da ref em `:93`; teste: `--ref=--output=<tmp>` com `--por-dia --desde` sai 2 e o arquivo não existe. Esforço P. Dono: autor do item (tech-lead/dev do PR 999).

**A2.** Evidência: `bin/forge-contador:93` (`%s`) e `:104` (assunto concatenado sem filtro). O git aceita qualquer byte no assunto; `%s` junta as linhas do parágrafo com espaço, mas mantém ESC, BEL, CR, DEL. Caminho de ataque: autor de qualquer commit de primeira linha sem `#n` na ref contada (commit direto, merge de outra branch, ou uma branch de terceiros passada em `--ref`) coloca OSC/CSI no assunto: muda título do terminal, apaga a tela, esconde linhas, ou com CR reescreve a linha impressa como `dia: ... itens=99`, que um leitor ou outra ferramenta lê como contagem. Severidade: baixa a média; requisito expresso do item. Correção mínima: `re.sub(r"[\x00-\x1f\x7f-\x9f]", lambda m: f"\\x{ord(m[0]):02x}", assunto)` antes de compor `fora:`; as linhas `dia:` só levam dígitos (`#\d+`) e não precisam. Teste: assunto com `\033[2J` e `\r` sai escapado, uma linha só. Esforço P. Dono: autor do item.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e sondas locais num repositório descartável; gitleaks, Semgrep CE e osv-scanner ausentes do PATH (lacuna; o diff não traz dependência nem segredo).
