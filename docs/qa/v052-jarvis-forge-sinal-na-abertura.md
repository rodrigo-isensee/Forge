---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-jarvis-forge-sinal-na-abertura
commit: 918d1253d4f2092678d7a2b4e07df248d591732e
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052 (PR 1811, sinal na abertura do `jarvis-forge`)

Etapa E900.487, segunda rodada, só o delta `9ddcf72f0..918d1253d` (teste e especificação de mutantes). Aprovado: os dois achados da primeira rodada estão fechados. Resta um recomendado. Não há afrouxamento real.

- ci: 918d1253d4f2092678d7a2b4e07df248d591732e verde

Lido no `gh pr checks 1811`, fora os checks que esperam parecer. Suíte no run 51946948140, do mesmo sha.

## Achados
- A3 (recomendado) tests/test_jarvis_forge_sinal.py:77 · O mínimo de posições (5) é menor que a janela tolerada (6): uma varredura de 5 ou 6 posições aceitaria o `claude` aberto em todas. Hoje são 10. Suba o mínimo para pelo menos a janela mais 1.

## Achados da primeira rodada
- **A1 (mutação instável): fechado.** O sinal é forçado em cada chamada de sistema, sem sorteio. Sem o subshell de um só ramo (com token ou sem), o teste reprovou em 3 de 3 rodadas, sempre na chamada 26, para `HUP` e `TERM`. No CI, os 7 mutantes da especificação nova morreram.
- **A2 (amostra sem mínimo): fechado.** O teto de tempo saiu: a varredura vai até a chamada que cria o processo e tem mínimo de posições. O valor do mínimo é o A3.

## Respostas ao brief
- **O `claude` aberto nas 6 últimas posições esconde o que o teste antigo pegava?** A tolerância é declarada (comentário do teste e corpo do PR) e justa. No código certo, a varredura tem 10 posições (2 a 11) e deixa o `claude` aberto nas posições 8 a 11 com `TERM` e 10 e 11 com `HUP`, igual em 3 rodadas, com e sem token: 12 sessões em 40. O limite antigo, de 3 em 120 voltas sorteadas, não cabe numa varredura forçada. O que passaria agora e poderia não passar antes: uma mudança que deixasse o `claude` aberto também nas posições ainda fechadas da janela (6 e 7 com `TERM`, 6 a 9 com `HUP`). Não construí mudança que faça isso. O atalho que espera o `claude` segue reprovando em qualquer posição.
- **Sem ptrace, reprova, pula ou passa calado?** Reprova. Com o ptrace negado por simulação: 4 erros (um por ramo e sinal), 0 pulados, `subprocess.SubprocessError: Exception occurred in preexec_fn.`. A mensagem não cita o ptrace.
- **Há afrouxamento real?** Não. O delta não toca produção, regra nem guarda; o teste é novo neste PR (não existe na base) e a especificação ganhou um mutante.

## Critério → teste → resultado
Só o que o delta alcança; o restante segue o aceito na primeira rodada.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sinal na abertura não deixa o atalho esperando o `claude` | `test_hup_e_term_na_criacao_do_claude_nao_deixam_a_sessao_aberta` | cada chamada de sistema até a criação | passou |
| A guarda é provada nos dois ramos, sem sorteio | mutantes por ramo, CI e sonda local | com e sem token | passou |
| Demais comportamentos do atalho | os outros 8 testes do módulo | n/a | passou |

## Cenários e resultado real

### Módulo no head
`python3 -B -m unittest tests.test_jarvis_forge_sinal -v`: `Ran 9 tests in 69.454s` e `OK`. Nenhum pulado.

### Vermelho antes do verde
```
vermelho: base=fa77f4ce556b head=918d1253d4f2 módulos=test_jarvis_forge_sinal (restrito por --modulos)
revertidos à base: changelog.d/v052-jarvis-forge-sinal-na-abertura.md, docs/qa/v052-jarvis-forge-sinal-na-abertura.md, docs/reviews/v052-jarvis-forge-sinal-na-abertura.md, docs/security/v052-jarvis-forge-sinal-na-abertura.md, scripts/jarvis-forge
mantidos no HEAD: tests/mutantes/v049-limpeza-jarvis-forge.json, tests/mutantes/v052-jarvis-forge-sinal-na-abertura.json, tests/test_jarvis_forge_sinal.py
tests.test_jarvis_forge_sinal.SinalNaAbertura.test_hup_e_term_na_criacao_do_claude_nao_deixam_a_sessao_aberta · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=8; prova (asserção)=1
```

### Mutantes (CI, run 51946948140)
`mutação (specs do diff)`: os 7 de `tests/mutantes/v052-jarvis-forge-sinal-na-abertura.json` e os 8 de `tests/mutantes/v049-limpeza-jarvis-forge.json` morreram, sem sobrevivente (`base=28c421b344da16369cd4240a42b67eca88678388`, a base do merge do PR no run). O delta não muda linha de guarda.

### Janela de carga (`cpu.stat` do cgroup)
| Momento | usage_usec | nr_throttled | throttled_usec |
|---|---|---|---|
| início | 28056447727 | 68746 | 25388633001 |
| fim | 30751217749 | 75483 | 28101268209 |

### Limites
Medido só nesta máquina (bash 5.3.9, x86_64) e no CI; sem `claude` real, tmux nem terminal. A falta de ptrace foi simulada no teste, não num kernel que o negue. A acessibilidade não se aplica.
