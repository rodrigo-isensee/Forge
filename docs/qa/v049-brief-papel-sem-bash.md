---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-papel-sem-bash
commit: 4c2269f3c6358acfe16ca776c72231f62e5f399c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049, brief a papel sem Bash (E1.3096, PR 1623)

- ci: 4c2269f3c6358acfe16ca776c72231f62e5f399c verde

CI lido por `gh pr checks 1623` no head: suíte 1/10 a 10/10, instalação, teto de pulados, árvore provada, "mutação (specs do diff)" e catraca (conferência) verdes; só esperam parecer e rótulo `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Achados
- A1 (recomendado) bin/forge-check:7445 · `destino_sem_bash` separa o `tools:` por vírgula; `Bash(a, b)` com vírgula no padrão seria lido como sem Bash. Nenhum agente do plugin tem isso hoje.

## Critério → teste → resultado
Sem especificação UX; obrigações tiradas do cartão E1.3096 (BRIEF-PASSOS-DE-COMANDO-A-PAPEL-SEM-BASH).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Destino sem Bash (software-architect, ux-designer) só leva PQ de arquivo | `test_destino_sem_bash_so_leva_prova_de_arquivo` | sem cmd, push nem pr; bloco não vazio | passou (vermelho na base: falha de asserção) |
| Destino com Bash sai como hoje | `test_destino_com_bash_mantem_as_provas_de_comando` | cmd, push e arquivo presentes | passou (controle: passa também na base, por desenho) |
| Quem tem Bash vem do `tools:` do agente | `test_quem_tem_bash_pelo_tools_do_agente` | tech-lead com Bash; agente inexistente = com Bash | passou (vermelho: API ausente) |
| `tools:` ausente, `Bash(padrão)`, fora do cabeçalho ou ilegível herda Bash | `test_agente_sem_tools_herda_o_bash` | UTF-8 inválido, sem `tools:`, forma com padrão | passou (vermelho: API ausente) |
| Fixture do selo não monta brief do arquiteto com PQ de comando | `test_selo_desenho_existente` (FimAFim) | prova de arquivo no selo | passou no CI |
| Mapa do forge-check lista o teste novo | `MapaDoForgeCheck` (CI) | nome em `FORGE_CHECK` | passou no CI |

## Cenários e resultado real
- Diff conferido contra o cartão: `bin/forge-check` (+20), `bin/forge-testes` (+1 nome no mapa), `tests/test_selo_desenho_existente.py`, teste novo, spec de mutantes, fragmento de changelog. Os dois arquivos fora do cartão original estão cobertos pelo ajuste de escopo E1.3112. Só `software-architect` e `ux-designer` não têm Bash em `agents/` e `stacks/*/agents/`, e o filtro os alcança.
- Vermelho antes do verde (`bin/forge-testes --vermelho 81c7175cd1637fea9544efa326497e08482b58cd --modulos test_brief_gerar_sem_bash`): `vermelho: base=81c7175cd163 head=4c2269f3c635`; revertidos à base `bin/forge-check`, `bin/forge-testes`, `changelog.d/...`; contagem: não prova (passa na base)=1; prova (API ausente)=2; prova (asserção)=1. O único que passa na base é o controle do lado com Bash, que deve passar nos dois.
- Mutantes: `--cobertura --base 81c7175cd1637fea9544efa326497e08482b58cd` lista as linhas 7436, 7443, 7445, 12306 e 12308 como cobertas por M1, M3, M4, M5, M6 e M7; M2 (UnicodeDecodeError) cobre o `except` da linha 7440. Nenhuma linha de guarda sem mutante. A rodada local de `bin/forge-mutante` foi recusada pelo semáforo (`load1/nproc 1.00 no teto 0.75`, nada executado); vale a do CI no mesmo sha, o check `mutação (specs do diff) (tests/mutantes/v049-brief-papel-sem-bash.json)` verde.
- Janela de carga: `cpu.pressure` não existe no cgroup (PSI desligado); `cpu.stat` lido uma vez, `usage_usec 79170205796`, `nr_periods 234474`. A rodada local foi só o vermelho de 3 s; o veredito da suíte e da mutação vem do CI.
- Afrouxamento real: não há. O filtro só tira PQ de comando, push e PR do brief de quem não tem Bash para rodá-los; a prova de arquivo continua e a de quem tem Bash sai igual. Nenhuma regra com ID, invariante de `tests/config.json` ou ADR 0003 mudou no diff.
