---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-arvore-conferida
commit: 4341927770bbe3c0691046caf6de25ad71d0f552
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (E1.3848, PR 1723)

afrouxamento real: não. Os quatro usos da conferência passaram a recusar mais casos, a lista do envio cai na suíte inteira quando o índice não é simples, e nenhum bloqueio de hoje saiu.

## Achados
- A1 (bloqueante) .githooks/pre-push:282 · reproduzido: entrada do índice com marca que dispensa a releitura passa por árvore limpa e a prova verde é gravada; contraria o requisito da linha 278. Correção: `ls-files -s -v`, aceitar só a marca `H` fora do modo 160000, com teste das duas marcas.
- A2 (recomendado) .githooks/pre-push:303 · reproduzido: a leitura dos não rastreados ainda segue a configuração da cópia, ao contrário das outras do mesmo trecho. Correção: `-c core.fsmonitor=false` também aqui, com teste que rode o gancho inteiro.

## Sondas
- S1 · arquivo rastreado com `assume-unchanged`, mudado no disco, envio com `FORGE_PREPUSH_SUITE=1` · espera: sem prova · obtido: `.verde` gravada; com a correção, sem prova
- S2 · arquivo rastreado com `skip-worktree`, mudado no disco, envio com `FORGE_PREPUSH_SUITE=1` · espera: sem prova · obtido: `.verde` gravada; com a correção, sem prova

## Parecer
Reprovado pelo A1. A direção está certa e a correção é pequena; o A2 vai no mesmo trecho, porque o arquivo só muda por aplicação do dono.

**Diff igual ao trecho aplicado?** Sim: as linhas do gancho, das duas specs e do teste novo são idênticas às do trecho pronto. O commit seguinte só põe o módulo de teste no mapa do `bin/forge-testes`.

**A correção basta e cria recusa nova?** Basta para os dois achados, conferido em cópia descartável. O envio comum deu o mesmo resultado nos três modos, com e sem a correção. Seguem limpos: link simbólico, executável, nome com acento ou quebra de linha, índice em outros formatos e três idiomas de ambiente. O checkout parcial deixa de contar como limpo, o que é o correto: ele perde só a prova e o atalho, e o envio segue.

**O que muda junto, fora do gancho:** em `tests/mutantes/v049-prepush-arvore-conferida-2.json`, as guardas do índice ilegível e do modo 160000 citam o texto da linha antiga e precisam do novo; as duas guardas novas entram na outra spec, que tem espaço.

**Conferido aqui:** os 10 casos do teste novo verdes, também contra a cópia corrigida; `shellcheck` sem aviso no gancho atual e no corrigido. Suíte e mutação, pelo CI.

- ci: 4341927770bbe3c0691046caf6de25ad71d0f552 verde
