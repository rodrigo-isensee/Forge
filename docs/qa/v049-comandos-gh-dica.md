---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-comandos-gh-dica
commit: 4cfa21b4c2bc5fdc91dac0a57761acac36c2577f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-07
---
# QA: v049 (GH-DICA-EVENT-LISTEN, E1.934)

Veredito no head 4cfa21b4: aprovado. Diff testado: `skills/qa-testing/comandos.md` (seção nova), `tests/test_comandos_gh_dica.py` (novo), uma linha em `bin/forge-testes` (mapa) e o fragmento do changelog. Sem guarda nova de código, sem mutante declarado.

- ci: 4cfa21b4c2bc5fdc91dac0a57761acac36c2577f verde

Fora `bateria (pareceres)`, `bateria` e `catraca`, o `gh pr checks` do head está todo verde (suíte 1 a 10, instalação, catraca, teto de pulados). Só `bateria (espera parecer)` pendente, como esperado antes do parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Texto diz quais comandos imprimem a dica e traz a forma `--json --jq 2>/dev/null` | `test_item_traz_a_forma_e_nomeia_a_dica` | seção ausente ou sem a forma | passou; vermelho na base |
| Não cala o stderr do `gh pr create` | `test_reprova_item_que_cala_o_stderr_do_create` | `2>/dev/null` no create | passou |
| `2>/dev/null` só com `--json` | `test_reprova_2_dev_null_sem_json` | view sem campos | passou |
| Sem promessa de flag ou variável que desligue a dica | `test_reprova_flag_ou_variavel_inexistente` | `GH_` e `--no-hint` | passou |
| Laços de `esperar-estado` já redirecionam e leem o rc | `test_lacos_do_esperar_estado_ja_redirecionam` | mínimo de 2 chamadas (guarda de suíte vazia) | passou |
| Mapa do `bin/forge-testes` | conferência manual abaixo | primeiro casamento vence | passou |

## Conferências pedidas
1. Calar o stderr não esconde erro que a receita precise ler: confirmado. `gh pr view 99999999 --json state --jq .state 2>/dev/null` sai com rc=1 e stdout vazio; o estado real (`OPEN`) sai com rc=0. Os laços de `skills/esperar-estado/SKILL.md:22` e `envio-longo.md:45` já usam `|| { fim=erro; break; }` sobre o rc.
2. O texto bate com a ferramenta: medido no `gh` desta máquina, o stderr de `gh pr view ... --json` traz a dica (`event listen`, 2 ocorrências) e o de `gh pr checks`, `gh pr list --head` e `gh run list` traz 0. A parte do `gh pr create` não foi exercida (criaria PR real); a afirmação de que ele imprime a dica fica por conta do autor e não é coberta por prova minha.
3. O mapa não tira nada do plano de outro módulo: o `MAPA` usa o primeiro casamento (`bin/forge-testes:387-390`); a regra nova de `comandos.md` precede a genérica de `skills/(…|qa-testing)/.*` e leva `CONTEUDO + test_comando_pronto` mais o teste novo, superconjunto do plano anterior. A regra de `esperar-estado` só ganhou o teste novo. `--listar skills/qa-testing/comandos.md` mostra `test_comando_pronto` e `test_comandos_gh_dica` no plano.

## Execução (cópia própria, `FORGE_SUITE_PROCS=1`, um módulo por vez)
- `python3 -m unittest tests.test_comandos_gh_dica`: 8 testes, OK.
- `python3 -m unittest tests.test_comando_pronto`: 3 testes, OK.
- `python3 -m unittest tests.test_esperar_estado`: 20 testes, OK.
- Vermelho (`bin/forge-testes --vermelho origin/develop --modulos test_comandos_gh_dica`, rc=0): `vermelho: base=436483d2f3c8 head=4cfa21b4c2bc`; revertidos à base `bin/forge-testes`, o fragmento e `comandos.md`; `test_item_traz_a_forma_e_nomeia_a_dica` falha na base e passa no head (prova por asserção); os 7 demais passam na base (testes do verificador `problemas` e de regressão, que a base já satisfaz), sem derrubar o veredito.
- Mutação: não se aplica (diff só de texto e mapa; sem guarda nova, sem spec em `tests/mutantes/`).
- Acessibilidade e E2E: não se aplicam (sem tela).
