---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-papel-sem-bash
commit: 4c2269f3c6358acfe16ca776c72231f62e5f399c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (brief a papel sem Bash, PR 1623)

Gatilhos: controle do Forge (bin/forge-check, gerador de brief)

Escopo lido: `git diff 81c7175c..4c2269f3` inteiro (bin/forge-check, bin/forge-testes, changelog.d, tests/test_brief_gerar_sem_bash.py, tests/test_selo_desenho_existente.py, spec de mutantes). CI do head 4c2269f3 verde, fora `bateria (espera parecer)` e `catraca (espera rótulo)`.

**Afrouxamento real: não.** `destino_sem_bash` (bin/forge-check:7432) só é chamada em `montar_brief` (bin/forge-check:12306): muda o modelo de brief, não o portão. A forma do selo (`forma: sem PQ`, bin/forge-check:9414) e o conferente (bin/forge-check:10704, `tools:` lido do mesmo `agente_no_plugin`) ficam iguais; o brief preenchido segue conferido como antes.

Pontos pedidos:
- **Sem Bash não escapa da prova de arquivo:** o filtro (bin/forge-check:12306-12308) mantém `- PQ-N (arquivo)` e toda linha fora de `- PQ-N (`; a linha de arquivo sai sempre (bin/forge-check:12280), e o selo segue exigindo ao menos um PQ. Teste `test_destino_sem_bash_so_leva_prova_de_arquivo` rodado: verde.
- **Quem finge não ter Bash:** o `tools:` vem só do plugin em uso (`PLUGIN`, bin/forge-check:206), por `agente_no_plugin` (nome `[a-z0-9-]+`, arquivo regular, sem link, dentro do plugin, achado único). Sondas: `forge:../agents/tech-lead`, `forge:Tech-Lead`, `tech-lead`, vazio, `None` e agente ausente dão False (mantém todas as provas). Mudar `tools:` exige PR em `agents/`, que já é gatilho deste portão.
- **Papel com Bash perdendo as provas de comando:** só com cabeçalho fora da forma em vírgula (A1). Hoje todos os agentes do plugin e das stacks usam `tools: A, B, C` e só software-architect e ux-designer ficam sem Bash.
- **Cabeçalho malformado:** ilegível (bytes inválidos) dá False; mas `tools:` vazio, lista YAML (em linha ou em bloco), valor entre aspas, separação por espaço e frontmatter sem fechamento com `tools:` no corpo dão True (A1).

## Achados
- A1 (recomendado) bin/forge-check:7445 · não explorável: só com edição revisada de agents/. Forma de tools: não reconhecida (vazio, lista YAML, aspas, espaço, sem fechamento) vira "sem Bash" e o brief de papel com Bash perde cmd, push e pr. Falhe fechado: True só para lista em vírgula de nomes simples sem Bash.

## Sondas

## Detalhe dos achados
**A1** · evidência: bin/forge-check:7442-7445 (`^tools:(.*)$` e `split(",")`), sonda local com `agente_no_plugin` trocado por arquivo de teste: `tools: [Read, Bash]`, `tools:\n  - Read\n  - Bash`, `tools: "Read, Bash"`, `tools: Read Bash`, `tools:` vazio e frontmatter sem `---` de fechamento → `destino_sem_bash` True; `tools: Read, Bash`, `Bash(git:*)` e CRLF → False. · caminho de ataque: nenhum realista; exige mudar o cabeçalho de um agente do plugin por PR revisado, e o selo continua aceitando o brief que o Jarvis completar à mão. O risco é de robustez: um agente com Bash escrito noutra forma recebe brief sem as provas de comando, push e PR. · severidade: baixa · correção mínima: em `destino_sem_bash`, exigir frontmatter fechado e valor de `tools:` casando `[A-Za-z_][\w()*:, -]*` não vazio; fora disso, False; e um caso de teste por forma acima. · esforço: P · dono: tech-lead (autor do PR).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, teste novo e `test_selo_desenho_existente` rodados (22 testes, verdes), sonda local da função; suíte inteira pelo CI do head. Sem varredura de segredos ou de dependências: o diff não toca dependência nem configuração com credencial.
