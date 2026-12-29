---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-contador-rede-sem-config-da-copia
commit: f1ccc11269bc64be1acaa6f968f2fa27e8aaf6c4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, leitura de rede do contador sem a config da cópia (PR 1891, E1.4207)

- ci: f1ccc11269bc64be1acaa6f968f2fa27e8aaf6c4 verde

Fora desse verde, só o check que espera o parecer. Suíte e mutação são as do CI; as quatro specs do diff passaram lá.

## O que foi conferido
- **Conserto:** o `ls-remote` e o `fetch` passam pelo `rede_do_usuario` que o `forge-check` já usa, sem cópia da lógica. As demais leituras recebem o mesmo ambiente, e a busca do objeto que falta numa cópia parcial herda as mesmas trocas. A conferência de commit (`existe`) roda sem transporte.
- **Testes no head:** `tests.test_forge_contador`, 92 testes, verdes (git 2.53.0).
- **Os casos novos provam o defeito:** a classe `ConfigDaCopia` rodada contra o `bin/forge-contador` da base falha em T1 a T7, e L1 a L4 passam nas duas versões, como diz o corpo do PR.
- **Sonda própria, com ssh falso:** com o `core.sshCommand` gravado no escopo de worktree ou num arquivo incluído pela config local, a base roda o programa da cópia e o head não.
- **Variáveis herdadas:** `GIT_SSH_COMMAND` e `GIT_CONFIG_COUNT` de quem chama seguem vencendo na sonda. `GIT_ALLOW_PROTOCOL=https` recusa o origin ssh. `GIT_NO_LAZY_FETCH` e `GIT_CONFIG_GLOBAL` estão cobertos pelos testes, e `GIT_TERMINAL_PROMPT=0` segue fixo no código.
- **`plugin.json` ilegível:** só vira erro quando o arquivo está na ref; ausente, a versão continua saindo da marca, como antes.
- **Dois testes antigos com git falso** (`RitmoPorDia` e `InicioDevelop`): só mudou como o falso acha o `log`, de posição fixa para argumento exato, porque agora há opções globais antes dele. A saída falsa e as afirmações são as mesmas.
- **Specs realinhadas** (`v048-contador-develop-atual-2.json` e `v0480-contador-versao.json`): mesma guarda, mesma inversão e mesmo teste; só o trecho procurado acompanha o código novo.

## Efeito declarado
Aceito. A credencial ou o ssh gravados só na cópia deixam de valer nesta leitura, que é a regra já em uso no `forge-check`. A sonda com `core.sshCommand` e o teste T5 com `credential.helper` mostram o erro com código 2, a chave que não valeu (sem o valor) e onde gravá-la; `--ref` com uma ref local continua sendo a saída sem rede. O corpo do PR e o changelog dizem isso.

O endereço do origin, os apelidos de URL e o `http.*` da cópia (proxy incluído) seguem valendo, como no `forge-check`; o corpo declara o endereço fora do escopo.

## Afrouxamento
afrouxamento real: não

A leitura só fica mais restrita: programa e credencial da cópia deixam de valer, os protocolos ficam limitados e a versão estimada em silêncio vira erro. A `GIT_ALLOW_PROTOCOL` de quem chama substitui a lista calculada, mas ela já mandava antes, então nada novo é liberado. Nenhuma afirmação de teste foi retirada e `tests/config.json` não muda.

## Sondas

## Parecer
Aprovado, sem achados. Não verificado aqui: servidores ssh e https reais, leitura atrás de proxy e outras versões do git, os mesmos limites que o corpo do PR declara.
