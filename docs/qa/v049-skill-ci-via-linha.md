---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-skill-ci-via-linha
commit: 3fa1f73b7375a783e1119891119a795a7dd5f8f0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 skill-ci-via-linha (E1.2044, PR 1463)

- ci: 3fa1f73b7375a783e1119891119a795a7dd5f8f0 verde

1.ª rodada, head 3fa1f73b (o remoto a3483d51 só soma o parecer de review). Diff da entrega contra a base c61cbc5a: 2 skills (uma linha cada), 1 teste, 1 fragmento de changelog. Sem código de produção, sem contrato, sem UI (acessibilidade e E2E: n/a).

## Achados
- A1 (recomendado) tests/test_pre_envio_brief.py:223 · `test_brief_esqueleto_e_skills_citam_a_forma_via` agora só confere brief e esqueleto; o nome e o docstring ainda falam de skills, que passaram ao teste novo. Renomear no próximo toque.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| As duas skills trazem as duas formas inteiras da linha `- ci:` (a 2.ª com dois `<sha40>`) | `test_as_skills_trazem_a_linha_via_inteira` (subTest por skill) | exatamente 2 formas entre crases; o 2.º sha40 não pode faltar | passou |
| A forma escrita na skill é aceita pelas regexes do `forge-check` (`PROVA_DO_CI`, `PROVA_DO_CI_VIA`) com sha40 no lugar | mesmo teste, `fullmatch` com 40 `a` | sha de 40 caracteres, sem sufixo extra | passou |
| Comentário vai na linha de baixo, dito na skill | mesmo teste, `assertIn("linha de baixo")` | texto presente | passou |
| Brief e esqueleto seguem citando `verde via <sha40 do descendente` | `test_brief_esqueleto_e_skills_citam_a_forma_via` | n/a | passou |
| Skills seguem citando os checks fora da linha do CI | `test_as_skills_citam_os_checks` | n/a | passou |
| Corte de "obrigatório para o merge" na engineering-practices | leitura do diff e busca de usos | n/a | ver julgamento |

## Provas à mão
- `python3 -m unittest tests.test_pre_envio_brief` no head: 39 testes, OK.
- Vermelho (`bin/forge-testes --vermelho c61cbc5a90b03c3867e05667c1ef8ba3a927eb22 --modulos test_pre_envio_brief`):
  `vermelho: base=c61cbc5a90b0 head=3fa1f73b7375 módulos=test_pre_envio_brief (restrito por --modulos)`;
  `test_as_skills_trazem_a_linha_via_inteira · H=ok · B=falha · prova (asserção)`; os outros 38 passam na base (testes de regras que o diff alcança, não novos); `contagem: não prova (passa na base)=38; prova (asserção)=1`.
- Mutação manual no diff, árvore restaurada após cada uma: trocar `ci: <sha40> verde via <sha40>` por `ci: verde via <sha40>` na qa-testing derruba o teste (FAILED); trocar "Comentário, na linha de baixo." por "Comentário no fim." na engineering-practices derruba o teste (FAILED).
- CI do head 3fa1f73b (check-runs do commit): `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `catraca (conferência)`, `instalação (python 3.14)`, `teto de pulados (python 3.12)` e as 10 partes de `suíte (python 3.12)` em success; `bateria (suíte verde, falta parecer)` success e `catraca` success. Sem rerrodar o SHA.

## Julgamento do corte de texto
O corte de "obrigatório para o merge" na engineering-practices é aceitável: a obrigação segue escrita na fonte única, `R-QA` (docs/regras/R-QA.md:12) e `R-FLUXO`, que o texto da skill já cita por ID e pelo `PARECER-LE-O-CI`; nenhuma invariante em `tests/config.json` pede a frase (busca sem ocorrência) e a bateria do CI, que roda os testes estruturais, passou. A linha que ficou no lugar traz o que o agente precisa executar (a forma exata do `- ci:`), então o corte troca justificativa repetida por instrução acionável, sem afrouxar regra.

## Cenários e resultado real
Nenhum defeito encontrado; nenhum bug em `docs/qa/bugs/`. Falha de API, permissão e teclado: n/a (mudança só de texto de skill e teste estrutural).
