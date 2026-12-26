---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-jarvis-forge-sinal-na-abertura
commit: e167bd4ebb9e0e3e7fe0166b632f7174a854f46e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052 (PR 1811, sinal na abertura do `jarvis-forge`)

Etapa E900.455, primeira rodada, no head e167bd4ebb9e0e3e7fe0166b632f7174a854f46e.

Gatilhos: segredos e configuração (credencial entregue ao `claude`).

## Resumo
Aprovado, sem achado. O PR muda uma linha de comportamento, `scripts/jarvis-forge:500`: o `claude` abre num subshell com `exec`, com e sem token.

- **O token continua só no ambiente do `claude`?** Sim. O prefixo de ambiente vale só para o `exec` (`scripts/jarvis-forge:500`); a variável segue sem exportação e é apagada na linha 501. Como na develop, a consulta de permissões ao `gh` também o recebe (linhas 484 e 487, fora do diff). Sem token, o `claude` abre sem a variável.
- **O laço que sobra guarda credencial?** Não. Ele nasce antes da leitura do token (linhas 465 e 475), e o seu `sleep` não o recebeu na medição.
- **O `claude` deixado aberto guarda credencial além do que a develop já guardava?** Não. É a mesma variável, no mesmo processo; a mudança torna essa sobra mais rara, sem zerá-la, como o PR declara.
- **Afrouxamento real:** não. Nenhuma guarda, regra ou teste saiu. Em `tests/mutantes/v049-limpeza-jarvis-forge.json` só o trecho de origem acompanha a linha nova; a guarda e o teste são os mesmos.

## Evidência
- Medição com `gh`, `claude`, `git` e `sleep` falsos e token inventado, cada um anotando se o recebeu no ambiente ou nos argumentos, no head e na develop (527d3b81b30ba68f94150077306ebb35d3f92896). Cenários: sessão inteira e HUP, TERM e KILL só no atalho. Resultado igual nos dois: ambiente do `claude` (e do que ele abre) e do `gh api`; nunca nos argumentos, no laço, no `git` ou na `forge-copia` do fim.
- `claude` sem permissão de execução: código 126, limpeza do fim executada e token ausente da saída, igual à develop.
- Testes locais: `tests.test_jarvis_forge_sinal` e `tests.test_jarvis_forge_limpeza` (33, OK), `tests.test_jarvis_forge_gh_token` (13, OK).
- O teste novo usa só token inventado e falsos, e o PATH dele não traz o `gh` nem o `claude` reais (`tests/test_jarvis_forge_sinal.py:110`).
- CI do head, rodada 51898008048: suíte (10 partes), instalação e mutação das duas especificações do diff verdes.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Limites: não medido com o `claude` real nem em terminal de verdade; a frequência das sobras é a que o PR declara, não remedida aqui além da amostra do teste novo. Ferramentas: leitura estática e sonda local; a suíte inteira fica no CI.
