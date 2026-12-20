---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-papel-sem-bash
commit: 4c2269f3c6358acfe16ca776c72231f62e5f399c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (BRIEF-PASSOS-DE-COMANDO-A-PAPEL-SEM-BASH, PR 1623)

Escopo lido: E1.3096 e o ajuste E1.3112 (6 arquivos, 21 linhas de código em `bin/`, dentro do teto de 120 do cartão). 1.ª rodada.

## Achados
- A1 (bloqueante) bin/forge-check:7445 · tools: lido em falha aberta: vazio, lista YAML ou entre aspas com Bash dão destino_sem_bash True e o brief tira cmd, push e pr de quem tem Bash (S1, S2). True só com nomes nus por vírgula sem Bash; o resto False, com teste por grafia.

## Sondas
- S1 · agente com `tools:` vazio no cabeçalho, `destino_sem_bash("forge:x")` · espera: False (sem lista, herda as ferramentas; mantém as provas) · obtido: True
- S2 · agente com `tools:` em lista YAML (`- Read`, `- Bash`), em `[Read, Bash]` e em `"Read, Bash"` · espera: False (tem Bash) · obtido: True nas três

## Parecer
Reprovado por A1. O resto está certo e simples:

- Comportamento pedido: o filtro em `montar_brief` corta só as linhas `- PQ-N (` que não são `(arquivo)`, depois de todos os geradores do bloco (cmd, push, pr do autor, pré-envio, docs, pr --previo, merge), e deixa as outras linhas (G3, formas de commit, relatório). Destino com Bash não passa pelo filtro: o bloco sai igual ao de hoje (teste `test_destino_com_bash_mantem_as_provas_de_comando`).
- Agente ausente ou nome fora de `forge:[a-z0-9-]+`, vazio ou `None`: False, com o `agente_no_plugin` existente (sondas locais em `forge:nao-existe`, `""`, `None`, nome sem `forge:`). `Bash(git:*)`, CRLF e `tools:` fora do cabeçalho: corretos. Os agentes de hoje (`agents/` e `stacks/*/agents/`) usam só a forma de vírgula: só arquiteto e ux dão True.
- Afrouxamento real: no caminho pretendido, não. As provas retiradas são as que o destino sem Bash não roda (o pedido mediu 202 de 385 briefs com PQ de comando a esses papéis); a conferência da entrega continua do lado de quem tem Bash. O afrouxamento é latente e é o A1: um agente com Bash escrito noutra grafia perderia as provas de comando sem aviso, o que a E1.2873 veda (prova de papel sem Bash não pode virar prova mais fraca).
- Mutantes: os 7 de `tests/mutantes/v049-brief-papel-sem-bash.json` cobrem as guardas novas; a mutação do CI no head passou (ordem do dono: vale como prova). Na volta, a correção do A1 pede um mutante para a guarda nova da grafia e um teste do ramo de falha por forma (vazio, lista em bloco, lista em colchetes, aspas).
- Teste novo rodado à mão: `python3 -m unittest test_brief_gerar_sem_bash` em `tests/`, 4 testes OK.
- Commits: Conventional Commits em português, um por mudança, com a etapa; changelog em fragmento.

- ci: 4c2269f3c6358acfe16ca776c72231f62e5f399c verde
Fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono; mutação das specs do diff verde.
