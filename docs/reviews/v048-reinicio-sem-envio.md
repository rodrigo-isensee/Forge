---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-reinicio-sem-envio
commit: fbe7c9f0bff5f603cd1e6f25a0862b48733b2ae7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (O6 PR-1, reinício sem envio), 1ª rodada (E14.175)

Escopo: diff `c6edfe25..fbe7c9f0`: `scripts/jarvis-forge` (`copias_a_conferir`, `recusar_se_nao_enviado` e a chamada antes de abrir), 7 testes em `tests/test_forge.py` (classe `JarvisForgeVigente`), 13 mutantes em `tests/mutantes/v048-reinicio-sem-envio*.json` e o fragmento do changelog.

## Achados
- A1 (recomendado) scripts/jarvis-forge:246 · com o ~/Forge em develop, homolog ou main e commit local, a mensagem manda `push origin develop`, que o `.githooks/pre-push:164` recusa; nessas três branches, sugira só o `log` ou mover o commit para uma `melhoria/*`.
- A2 (recomendado) scripts/jarvis-forge:215 · no `--dev` a lista de cópias importa `hooks/agentes.py` da vigente, que pode nem existir; aí só o ~/Forge é conferido, em silêncio; avise numa linha quando a leitura do agentes.json falha (o comentário já admite o caso).

## Parecer
Aprovado no código revisado. Faz o que a etapa pede, nem mais: recusa abrir sem sessão tmux aberta quando há commit fora de todos os remotos ou mudança rastreada no ~/Forge e nos clones e worktrees das branches registradas no agentes.json nas últimas 24 h; o resto passa. Regras: `R-FLUXO` e `R-VERIFY` intocadas; a mensagem só sugere `push origin <branch>`, sem `-u` nem `--force`.

- Trabalho não enviado de verdade: sonda real nesta máquina (funções extraídas do head, vigente real) listou 21 cópias e recusou 3, todas trabalho de fato fora do remoto: `v048-abrir-pr-tech-lead` (2 commits que `git cherry` contra o head remoto marca `+`), `v048-o1-espera-pendente-tech-lead` (1 commit) e `v048-semaforo-livre-devops-engineer` (`M hooks/pesado.py`). Nenhum falso positivo nas outras 18.
- Custo: a conferência inteira levou 2,6 s com 21 cópias (glob por prefixo, um `git` por cópia, `timeout 20` no Python); sem varredura de disco.
- Mensagem: uma linha por cópia com `git -C <cópia> push origin <branch>` e a alternativa `log`; o caso das branches protegidas é o A1.
- Leitura frouxa do estado (registro torto, `desde` não numérico, branch não texto) fica fora sem derrubar o válido, com teste. Estado ilegível deixa só o ~/Forge (falha aberta, declarada no comentário; A2).
- Falso do `git` no teste casa a linha exata por `-C <cópia>` (checklist 12), não substring; o `test_dev_...` afrouxado só aceita git com `-C ~/Forge`, e a vigente segue intocada.
- Tamanho: cerca de 53 linhas de código, um comportamento (H1).
- Mutantes: `bin/forge-mutante` nas duas specs: M1 a M11 morreram; M12 e M13 equivalentes, e concordo com a justificativa (o `[ -gt ]` com texto vale falso dentro do `if`; git que falha não escreve no stdout). `--cobertura --base c6edfe25` só diz `não coberto: scripts/jarvis-forge` (shell fica fora da ferramenta); conferi à mão as guardas do diff (`if` da abertura, `[ -d ]`, `fora`, `sujo`, `achou`, os filtros e o `== b`): cada uma tem mutante.
- Testes à mão: `python3 -m unittest tests.test_forge.JarvisForgeVigente` em ambiente limpo, 30 testes OK. `shellcheck scripts/jarvis-forge` sem aviso.
- Segurança: o `git status` em clone que o agente grava (fsmonitor) é o A1 do parecer de segurança (`docs/security/v048-reinicio-sem-envio.md`); cito, sem refazer (`R-SEGURANCA`). A correção dele muda este trecho e volta para revalidação do delta.

- ci: fbe7c9f0bff5f603cd1e6f25a0862b48733b2ae7 verde
