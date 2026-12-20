---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-papel-sem-bash
commit: fc52ed2f40a409b2351f5f308fe27fdce75f01cb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (BRIEF-PASSOS-DE-COMANDO-A-PAPEL-SEM-BASH, PR 1623)

Escopo: E1.3096, revalidação da volta (E1.3113). 2.ª rodada, só o delta.

Delta lido: `forge-check parecer delta docs/reviews/v049-brief-papel-sem-bash.md`, intervalo 4c2269f3c6358acfe16ca776c72231f62e5f399c..fc52ed2f40a409b2351f5f308fe27fdce75f01cb, sem o que veio da base; no domínio `bin/forge-check` (`destino_sem_bash`), `bin/forge-testes` (só a linha que já veio da `develop`, sem diferença contra ela) e `tests/test_brief_gerar_sem_bash.py`; o arquivo de mutantes, dispensado (teste do QA aprovado em 42831693). O código da volta é o 42831693; depois, só o merge da `develop` e o parecer de QA.

## Parecer
Aprovado. O A1 da 1.ª rodada está resolvido:

- `destino_sem_bash` agora só dá True quando todos os itens de `tools:` são nomes nus por vírgula (`[A-Za-z][\w-]*` com `(...)` opcional); qualquer outra grafia volta False e o brief mantém as provas de comando (falha fechada). O conserto é de 4 linhas, na mesma função, sem mecanismo novo.
- Sondas da 1.ª rodada refeitas no head: `tools:` vazio, lista YAML, `[Read, Bash]` e `"Read, Bash"` dão False. Sondas novas: vírgula sobrando no fim, nomes separados por espaço e `Bash(git:*)` dão False; `Read,Grep` sem espaço e espaço no fim dão True. Os agentes reais: arquiteto e ux True; tech-lead e qa False.
- Teste do ramo de falha por grafia (`test_grafia_fora_de_nomes_nus_mantem_as_provas`, com subTest por forma e o caso positivo com nome `mcp__`); a guarda nova tem mutante em `tests/mutantes/v049-brief-papel-sem-bash.json` (a linha `if not all(...)` de `bin/forge-check`). Rodado à mão: `python3 -m unittest test_brief_gerar_sem_bash` em `tests/`, 5 testes OK. O mutante local não rodou (semáforo da máquina acima do teto); vale a mutação das specs do diff, verde no CI do head.
- Afrouxamento real: não. As provas saem só do brief ao destino que declara `tools:` sem Bash na grafia de vírgula; grafia ambígua, agente ausente ou sem `tools:` mantêm o bloco inteiro, e a conferência da entrega segue com quem tem Bash.
- Commits da volta: Conventional Commits em português, com a etapa.

- ci: fc52ed2f40a409b2351f5f308fe27fdce75f01cb verde
Run 50681552798, as 10 partes da suíte, instalação, bateria e mutação das specs do diff verdes; fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.
