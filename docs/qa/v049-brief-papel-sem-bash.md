---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-papel-sem-bash
commit: 42831693e7a4fdd12386e11b8798474f5487a96b
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049, brief a papel sem Bash (E1.3096, PR 1623)

- ci: 42831693e7a4fdd12386e11b8798474f5487a96b verde

CI lido por `gh pr checks 1623` no head 42831693 (run 50679460849): verdes instalação, teto de pulados, árvore provada, "mutação (specs do diff)" e catraca (conferência), suítes 1/10, 2/10 e 4/10 a 10/10; esperam parecer e rótulo `bateria` e `catraca`. A parte 3/10 caiu em `test_forge.ConferirBrief.test_gerar_cita_as_decisoes_por_referencia_e_traz_a_marca_e_as_provas`: "origin/develop local em 3a1ba4a e o remoto em e9e80ee" (BRIEF-BASE-ATUAL-CONFERIDO). A develop avançou durante o run; o diff da volta (`destino_sem_bash` em bin/forge-check, spec de mutantes, teste do módulo `test_brief_gerar_sem_bash`) não toca esse teste nem a conferência de base. Sem relação com a entrega; o `ci:` acima vale com essa ressalva e o tech-lead decide o rerun (motivo: corrida com a develop viva, não bug do diff).

## Critério → teste → resultado (parecer completo anterior, head 4c2269f3, mantido)
Sem especificação UX; obrigações tiradas do cartão E1.3096 (BRIEF-PASSOS-DE-COMANDO-A-PAPEL-SEM-BASH).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Destino sem Bash (software-architect, ux-designer) só leva PQ de arquivo | `test_destino_sem_bash_so_leva_prova_de_arquivo` | sem cmd, push nem pr; bloco não vazio | passou (vermelho na base original: asserção) |
| Destino com Bash sai como hoje | `test_destino_com_bash_mantem_as_provas_de_comando` | cmd, push e arquivo presentes | passou (controle) |
| Quem tem Bash vem do `tools:` do agente | `test_quem_tem_bash_pelo_tools_do_agente` | tech-lead com Bash; agente inexistente = com Bash | passou |
| `tools:` ausente, `Bash(padrão)`, fora do cabeçalho ou ilegível herda Bash | `test_agente_sem_tools_herda_o_bash` | UTF-8 inválido, sem `tools:`, forma com padrão | passou |
| Grafia fora de nomes nus por vírgula não é destino sem Bash (A1 da volta) | `test_grafia_fora_de_nomes_nus_mantem_as_provas` | vazio, lista YAML, colchetes, aspas, colchetes sem Bash; controle True com `mcp__srv__ler` | passou; vermelho na base da volta: `H=ok · B=falha · prova (asserção)` |
| Fixture do selo não monta brief do arquiteto com PQ de comando | `test_selo_desenho_existente` (FimAFim) | prova de arquivo no selo | passou no CI |
| Mapa do forge-check lista o teste novo | `MapaDoForgeCheck` (CI) | nome em `FORGE_CHECK` | passou no CI |

## Volta (delta 4c2269f3..42831693, `forge-check parecer delta`)
No domínio: `bin/forge-check`, `tests/mutantes/v049-brief-papel-sem-bash.json`, `tests/test_brief_gerar_sem_bash.py`. O A1 recomendado do parecer anterior foi atendido: `destino_sem_bash` só dá True com nomes nus por vírgula; vazio, lista YAML, colchetes e aspas falham fechado (mantêm as provas de comando).

- Vermelho: `bin/forge-testes --vermelho 4c2269f3c6358acfe16ca776c72231f62e5f399c --modulos test_brief_gerar_sem_bash` abriu com `vermelho: base=4c2269f3c635 head=42831693e7a4`; contagem: não prova (passa na base)=4 (herdados, esperado); prova (asserção)=1.
- Mutantes: `bin/forge-mutante` recusa no sandbox; vale a do CI no head, "mutação (specs do diff)": M1 a M8 `morreu`, nenhum sobrevivente. As linhas de guarda mudadas na volta (checagem de grafia, linha 7447, e `fullmatch` de Bash sobre `n`, linha 7449) têm M8 e M4; o M4 foi reescrito para a variável nova.
- Janela de carga: a rodada local foi só o vermelho de 8 s; o veredito da suíte e da mutação vem do CI.
- Afrouxamento real: não há. A volta só endurece (falha fechada: na dúvida o brief mantém as provas de comando). Nenhuma regra com ID, invariante de `tests/config.json` ou ADR 0003 mudou.
