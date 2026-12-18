---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-gh-token-no-tmux
commit: 53b68cf3412a41d8867f452de8992a09220fc34f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (JARVIS-FORGE-GH-TOKEN-NO-TMUX, PR 1590), revalidação

Etapa E1.2836, volta por delta desde `545a4f03` (rodada anterior no git). Delta lido por `forge-check parecer delta`: no domínio só `scripts/jarvis-forge`; fora dele `README.md`, `changelog.d/`, `tests/test_jarvis_forge_gh_token.py` e `tests/mutantes/v049-gh-token-no-tmux.json`, lidos para conferir a cobertura. Modelo de ameaças: `docs/security/ameacas/v049-jarvis-forge-gh-token-no-tmux.md`.

Gatilhos: credencial (token do gh), escopo de permissão da conta, processo filho de terceiros.

afrouxamento real: não. Nenhuma regra, hook ou invariante muda; o delta só acrescenta avisos, uma pausa e a ordem `[ -n "$repo" ]` antes do `gh api`.

CI do head `53b68cf3`: todos os checks concluídos e verdes (suíte 10/10, mutação das duas specs do diff, instalação, catraca), fora `bateria (espera parecer)`, que espera este parecer. Rodados aqui: `tests.test_jarvis_forge_gh_token` e `tests.test_jarvis_forge_limpeza`, 36 testes, OK.

## Delta conferido
- O sinal de `:20-21` guarda só 0/1 (presença), nunca o valor; `${!v:-}` não quebra com `set -u`; o `unset` de `:22` segue antes de qualquer filho, e M1, M4, M7, M9 e M10 seguem como na rodada anterior.
- `:407` passa a exigir `repo` não vazio antes de entregar o token ao `gh api` (menos uma chamada com o token, sem efeito de privilégio).
- A conta do aviso de Admin segue saneada por `tr -cd` (`:410`); teste novo com ESC e BEL no login confere.
- A pausa de `:419` (`[ -t 2 ]`) depois de qualquer aviso de token roda no processo que abre o `claude`, ou seja, dentro do painel do tmux no caminho padrão. Teste com pty confere. A2 anterior: corrigido.

## Achados
- A1 (recomendado) scripts/jarvis-forge:370 · o aviso de GH_TOKEN descartado só sai com --sem-tmux ou já dentro do tmux; no caminho padrão o sinal de :21 morre no exec tmux e a reentrada não vê o token, então não avisa. Levar o sinal 0/1 no env de :370 ou avisar antes do exec

## Sondas

## Detalhe dos achados
**A1 (o A1 anterior, corrigido em parte).** Evidência: `scripts/jarvis-forge:20-21` calcula `token_herdado` no processo de fora; `:370` faz `exec tmux new-session` com `env FORGE_ABERTURA_FEITA=1 FORGE_LIMPEZA=... FORGE_LIMPEZA_TETO=...`, sem o sinal; a reentrada recalcula `:21` no ambiente do servidor tmux, que não tem `GH_TOKEN` (o `unset` de `:22` vale antes de o servidor nascer), e `:393` não avisa. O teste novo (`tests/test_jarvis_forge_gh_token.py:196`) só roda `--sem-tmux`. Sonda local, com o harness do próprio módulo, sem `--sem-tmux` e com `GH_TOKEN` exportado: rc 0, o `claude` recebe o token do login (certo), o valor não vaza (certo), e o aviso "ignorei o GH_TOKEN" não aparece. O `README.md:37` diz "avisa numa linha", o que não vale no caminho padrão. Caminho de ataque: o mesmo do A1 anterior (quem exporta o token do bot com o `gh` logado na conta Admin abre com Admin sem saber por quê; só o aviso de Admin de M6 sobra). Severidade: baixa. Correção mínima: acrescentar `FORGE_TOKEN_HERDADO="$token_herdado"` ao `env` de `:370` e, em `:21`, aceitar esse sinal só quando `FORGE_ABERTURA_FEITA` está definido (é 0/1, nunca o valor); ou emitir o aviso no processo de fora, antes do `exec`, sob a pausa de `:362`. Teste: o mesmo caso do `:196` sem `--sem-tmux`. Esforço P. Dono: `forge:devops-engineer`.

O texto de reabrir (`scripts/jarvis-forge:199`, `:211`, `:218`, `README.md:38`) segue mandando exportar o `GH_TOKEN`, que no `jarvis-forge` não tem efeito; é a decisão do dono de 04/12 e continua com ele pelo Jarvis (`R-DECISAO`), sem cartão aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, leitura do delta, os dois módulos de teste e uma sonda com o harness do módulo (caminho tmux com `GH_TOKEN` exportado). O tmux real não abre socket no sandbox; o caminho tmux foi exercido pelo tmux falso do módulo, que reentra só com o ambiente do servidor.
