---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p4-preview
commit: 61a0d8eb9821d65a1c4aff12e2db7a2a36313805
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (BP15 P4, preview por PR no modelo de CI dos projetos, PR 1115, 1ª rodada, E14.1179)

Diff lido: `e38e7371..61a0d8eb` (1 commit): `templates/projeto/.github/workflows/ci.yml` (2 passos no fim do job `suite`), `skills/ci-cd/SKILL.md` ("Ambientes e releases" e "Simulação de merge"), `tests/test_modelo_ci.py` (classe `Preview`, 12 casos), `tests/mutantes/v048-bp15-p4-preview.json` (M1 a M7) e `changelog.d/v048-bp15-p4-preview.md`. Contra a linha P4 do desenho `docs/arquitetura/bp15-entrega-de-produto.md:99`.

## Verificação
- ci: 61a0d8eb9821d65a1c4aff12e2db7a2a36313805 verde
- `gh pr checks 1115` no head 61a0d8eb: suíte 1/10 a 10/10, instalação, bateria (passos, verificações longas, python 3.14, pareceres), catraca e catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera do parecer.
- `python3 -m unittest tests.test_modelo_ci`: 30 testes, OK.
- `bin/forge-mutante tests/mutantes/v048-bp15-p4-preview.json`: M1 e M2 (`ci.yml:76`), M3 (`:91`), M4 (`:82`), M5 (`:83`), M6 (`:85`) e M7 (`:96`) morreram.
- `bin/forge-mutante --cobertura --base e38e7371`: rc 0, com `não coberto: templates/projeto/.github/workflows/ci.yml` (a ferramenta não extrai guardas de YAML); conferi à mão: as guardas do diff (`if:` das linhas 76 e 91, `case` da 82, `||` da 83, `if` da 85, retenção da 96) têm um mutante cada, e cada uma tem teste de comportamento do ramo de falha (os `if:` avaliados por contexto, o script do teto rodado com `bash -e`).
- Tamanho (H1): 26 linhas de código no `ci.yml`, um comportamento; dentro do teto.

## Contra o desenho (P4)
- As três condições no `if:` do teto (evento `pull_request`, `vars.PREVIEW_PASTA` preenchida, `head.repo.full_name == github.repository`); o envio só roda com `steps.teto.outcome == 'success'`, então herda as três.
- `retention-days: 2` (teste: até 3); teto e pasta por `env:`, nada de `${{ }}` em `run:` (o teste `Higiene` já existente cobre `run:`); job `suite` sem `secrets` (teste novo); `pull_request_target` já barrado por `tests/test_modelo_ci.py:154`.
- `actions/upload-artifact` fixado pelo mesmo SHA (v7.0.2) usado no CI do próprio Forge.
- Casos de abuso da seção 4: fork (teste `test_pr_de_fork_nao_roda`), `$(...)` em branch ou título (nada do evento entra em `run:`), pasta enorme (teto antes do upload), `secrets.` no job (teste falha).

## Enxugamento da skill (nenhuma regra saiu)
O autor encurtou 4 trechos, não 3: `skills/ci-cd/SKILL.md:43` (redação da linha de release, mesmo conteúdo), `:47` (tirou o parêntese "listar, conferir, editar"; o ponteiro para `R-FLUXO` fica), `:54` (frase de abertura da simulação, mesma instrução) e `:59` (tirou o exemplo de clone sem refs remotas; a proibição e a conferência por `git rev-parse refs/remotes/origin/<base>` ficam). Nenhum trecho de `invariantes` em `tests/config.json` sumiu (conferi cada string do arquivo contra a versão da base) e nenhum teste ou regra procura os trechos removidos (`grep` em `tests/`, `docs/regras/`, `skills/`, `agents/`).

## Achados
- A1 (recomendado) templates/projeto/.github/workflows/ci.yml:83 · `du -sm` não segue link simbólico e o upload-artifact segue: link na pasta do build para arquivo grande passa no teto (sonda: 5 MB por link, `du -sm`=0, `du -smL`=5). Sem gatilho novo (quem abre PR do próprio repo já edita o ci.yml); trocar por `du -smL`.

## Parecer
Aprovado. Faz o que a linha P4 pede, desligado por padrão (`R-CUSTO`), sem job novo, sem segredo e sem `pull_request_target`; as guardas têm mutante e teste do ramo de falha; o enxugamento da skill não tirou regra. A1 é recomendado: o teto pode ser contornado por link simbólico, mas só por quem já tem escrita no repositório e poderia mudar o próprio workflow no PR (o `pull_request` roda o `ci.yml` da branch), então não abre ataque novo; vira cartão depois do merge, e a segurança pode querer citá-lo no parecer dela.
