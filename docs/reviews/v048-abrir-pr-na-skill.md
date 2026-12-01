---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-na-skill
commit: 9b4db9fe1fa7b156c5427ea9f97995c0b43d93f2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.1084, PR 1094, a skill de briefs aponta o forge-abrir-pr; revalidação da volta 1)

Revalidação (H3): li só o delta de `forge-check parecer delta docs/reviews/v048-abrir-pr-na-skill.md`, intervalo 085cbf0e0c8e4ec0c8ed07963ea5e3511e5aca51..9b4db9fe1fa7b156c5427ea9f97995c0b43d93f2, no domínio: `changelog.d/v048-abrir-pr-na-skill.md`, `skills/briefs-e-conferencia/SKILL.md`, `tests/config.json`, `tests/test_forge.py`. Commits da volta: ef46d45b e 9b4db9fe, Conventional Commits em português; só documentação e teste, dentro do teto H1.

## Bloqueantes da 1.ª rodada
- A1 resolvido: `skills/briefs-e-conferencia/SKILL.md:22` aponta `forge-abrir-pr <p> --titulo <t> --secoes <arq> --brief <brief>`; o invariante em `tests/config.json` acompanha. O teste novo `test_a_skill_cita_toda_opcao_obrigatoria_do_usage` lê o `usage:` do `--help` real, tira o que está entre colchetes e exige cada opção obrigatória na skill; `test_sonda_do_review_a_forma_sem_titulo_falha` repete a sonda S1 (saída 2, `--titulo` no erro).
- A2 (recomendado) atendido na mesma volta: o ponteiro saiu de "Antes de delegar" para "Ao receber a entrega" e diz quem roda (o `tech-lead`) e quando (após o push); o teste confere `pr_criar` = `tech-lead` em `hooks/conformidade.json` e que a linha não voltou à seção do brief.
- Reescritas de saldo de caracteres ("senão" → "ou", "Ele vai" → "Vai", o parêntese de `envio-de-parecer.md` tirado): sem perda de regra; o detalhe segue no arquivo apontado.

## Verificação
- Testes do diff: `python3 -m unittest tests.test_forge.AbrirPrApontadoNaSkill tests.test_forge.RegrasInviolaveis` → `Ran 7 tests`, `OK`.
- Mutantes à mão: tirar ` --titulo <t>` da skill deixa 2 vermelhos (`test_a_skill_aponta_o_comando_com_opcoes_que_ele_aceita`, `test_a_skill_cita_toda_opcao_obrigatoria_do_usage`: "--titulo é obrigatória e falta na skill"); trocar "o `tech-lead` o abre" por "o Jarvis o abre" deixa vermelho `test_sonda_da_seguranca_quem_roda_e_o_tech_lead`. Testes de comportamento (rodam o `--help` real com `-I` e ambiente limpo).
- Checks: `gh pr checks 1094` no 9b4db9fe com tudo `pass` fora `bateria (espera parecer)`, que aguarda o parecer.

## Parecer
Aprovado: A1 corrigido na skill e coberto pelo teste das opções obrigatórias; A2 atendido.

- ci: 9b4db9fe1fa7b156c5427ea9f97995c0b43d93f2 verde
