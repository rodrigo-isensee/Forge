---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-skill-ci-via-linha
commit: 3fa1f73b7375a783e1119891119a795a7dd5f8f0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2045, PR 1463, linha `- ci:` inteira nas skills)

Gatilhos: controle do Forge (texto das skills que instrui o portão PARECER-LE-O-CI e o teste que o prende às regexes do `forge-check`).

- ci: 3fa1f73b7375a783e1119891119a795a7dd5f8f0 verde

## Lido
- Diff `c61cbc5a..3fa1f73b`: `skills/engineering-practices/SKILL.md:56`, `skills/qa-testing/SKILL.md:29`, `tests/test_pre_envio_brief.py:226-241`, `changelog.d/v049-skill-ci-via-linha.md`. De `3fa1f73b` ao head remoto `2731711c` só entram `docs/reviews/` e `docs/qa/` (nada em `skills/`, `tests/`, `bin/`).
- As duas skills mostram as formas inteiras `- ci: <sha40> verde` e `- ci: <sha40> verde via <sha40>`; com os sha40 trocados, casam `PROVA_DO_CI` e `PROVA_DO_CI_VIA` (`bin/forge-check:2569` e `:2586`, ancoradas e com fim de linha). A forma `via` continua presa em código a `so_pareceres_ate` (`bin/forge-check:2590`: descendência e diff só em pastas de parecer, falha fechada); o texto não afrouxa a verificação, só tira a cópia errada do sufixo solto.
- Teste novo `test_as_skills_trazem_a_linha_via_inteira`: rodei `ChecksForaDaLinhaDoCi` (6 testes, OK). O assert de igualdade da lista de formas barra forma extra ou faltando.

## Corte de "obrigatório para o merge"
Aceitável. A obrigação não mora na skill: segue na fonte única (`docs/regras/R-QA.md:12`, invariante `tests/config.json:491`, intocada; `R-FLUXO`) e é aplicada pela proteção de branch e pelo `checks_do_head`/`forge-fechar` (`bin/forge-check:2565-2568`). A skill mantém "Sem CI verde, não aprova nem rerroda o SHA", que é a instrução que o portão executa. Sem perda de controle.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do diff e execução dos testes afetados; varredura de segredos e de dependências não se aplica (diff só de texto e teste, sem dependência nova).
