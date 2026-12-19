---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-gh-token-no-tmux
commit: d5c8291028f5e8bb14a9dbd86ed7e9bdb63d53a8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (JARVIS-FORGE-GH-TOKEN-NO-TMUX, PR 1590), revalidação

Etapa E1.2899, volta por delta desde `53b68cf3` (rodada anterior no git). Delta lido por `forge-check parecer delta`: no domínio, `scripts/jarvis-forge` (commit `cefcc88c`) e `bin/forge-testes` (só o que veio da develop pelo merge `0cd59241`; contra a develop o diff do PR em `bin/forge-testes` segue só incluindo `test_jarvis_forge_gh_token` no mapa); fora dele, `tests/test_jarvis_forge_gh_token.py` e as duas specs de `tests/mutantes/` (`v049-gh-token-no-tmux.json`, `v049-limpeza-jarvis-forge-2.json`), lidos para conferir a cobertura. Modelo de ameaças: `docs/security/ameacas/v049-jarvis-forge-gh-token-no-tmux.md`.

Gatilhos: credencial (token do gh), escopo de permissão da conta, processo filho de terceiros.

afrouxamento real: não. Nenhuma regra, hook ou invariante muda; o delta só leva um sinal 0/1 pela reentrada do tmux para o aviso sair no caminho padrão.

CI do head `d5c82910`: todos os checks concluídos e verdes (suíte 10/10, mutação das três specs do diff, instalação, catraca, pareceres). Rodados aqui: `tests.test_jarvis_forge_gh_token` e `tests.test_jarvis_forge_limpeza`, 37 testes, OK.

## Delta conferido
- O sinal só leva 0/1: `scripts/jarvis-forge:20-21` atribui só os literais `0` e `1`, e `:373` passa `FORGE_TOKEN_HERDADO="$token_herdado"` (com `printf '%q'`) ao `env` da reentrada; o valor do token nunca entra no argv do tmux. O teste `test_gh_token_herdado_descartado_avisa_no_modo_padrao_com_tmux` confere que o valor não aparece na saída nem nos argumentos do tmux falso.
- Só vale na reentrada: `:24` exige `FORGE_ABERTURA_FEITA` não vazio e o valor exato `1`; qualquer outro valor (inclusive um token colado no lugar) é descartado.
- Apagado antes de qualquer filho: `:25` faz `unset FORGE_TOKEN_HERDADO` antes do parse dos argumentos e de qualquer comando externo; a lista `&&` de `:24` não derruba o `set -e` quando o teste falha.
- Forjar não vaza nem suprime: o sinal só pode subir `token_herdado` para 1 (aviso a mais, sem efeito de privilégio); não há caminho que o leve de 1 para 0, porque `:21` já calcula a presença no ambiente da própria reentrada antes de `:24`. O token entregue ao `claude` continua o do login do gh (`:401`, `:425`), sem relação com o sinal.
- A spec `tests/mutantes/v049-gh-token-no-tmux.json` ganhou o mutante que tira o sinal do `env` de `:373`, morto pelo teste novo; a spec `v049-limpeza-jarvis-forge-2.json` só foi realinhada ao texto novo de `:373`. Mutação das duas verde no CI do head.

Achados anteriores: A1 (recomendado, aviso que não saía no caminho padrão) corrigido, pela primeira das correções propostas (sinal 0/1 no `env` da reentrada, aceito só com `FORGE_ABERTURA_FEITA`), com o teste pedido (o caso sem `--sem-tmux`).

Sondas locais (trecho `:18-25` isolado, `env -i`, imprimindo o sinal e quantos filhos veem `FORGE_TOKEN_HERDADO`): só o sinal solto → 0, filhos 0; reentrada com sinal 1 → 1, filhos 0; reentrada com sinal 0 e token no ambiente → 1, filhos 0; reentrada com um valor de token no lugar do sinal → 0, filhos 0; reentrada sem sinal → 0, filhos 0. Nenhuma prova bloqueante, por isso o bloco de sondas fica vazio.

## Achados

## Sondas

## Detalhe dos achados
Sem achado novo. O texto de reabrir que manda exportar o `GH_TOKEN` segue como decisão do dono de 04/12, com ele pelo Jarvis (`R-DECISAO`), sem cartão aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura do delta, os dois módulos de teste e as sondas do trecho do sinal. O tmux real não abre socket no sandbox; o caminho tmux foi exercido pelo tmux falso do módulo.
