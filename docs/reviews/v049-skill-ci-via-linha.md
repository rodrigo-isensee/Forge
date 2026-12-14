---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-skill-ci-via-linha
commit: 3fa1f73b7375a783e1119891119a795a7dd5f8f0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2043, PR 1463, linha `- ci:` inteira nas skills)

Diff lido: c61cbc5a..3fa1f73b (`skills/engineering-practices/SKILL.md`, `skills/qa-testing/SKILL.md`, `tests/test_pre_envio_brief.py`, `changelog.d/v049-skill-ci-via-linha.md`) e o corpo do PR 1463. Esta é a 1.ª rodada e não há parecer anterior da branch, então o delta é o diff inteiro.

## Conferências do brief
- `skills/engineering-practices/SKILL.md:56` e `skills/qa-testing/SKILL.md:29`: as duas formas aparecem inteiras, `- ci: <sha40> verde` e `- ci: <sha40> verde via <sha40>`, com "(o 2.º, do descendente)" e "Comentário, na linha de baixo". Isso fecha a cópia do sufixo solto que gerava `- ci: verde via <sha>`.
- Teste `test_as_skills_trazem_a_linha_via_inteira` (`tests/test_pre_envio_brief.py:230`): extrai as formas entre crases da linha PARECER-LE-O-CI e exige exatamente as duas, nessa ordem. Com os sha40 trocados, elas casam `PROVA_DO_CI` e `PROVA_DO_CI_VIA` por `fullmatch`, as mesmas regexes de `bin/forge-check:2569` e `:2586`. O teste também exige "linha de baixo". É mais estrito que a checagem de substring que saiu do teste vizinho.
- Mutantes à mão, os dois mortos: com a linha da base em `qa-testing`, o teste falha; com `verde via <sha>` em `engineering-practices`, falha por `Lists differ`.
- Corte de "obrigatório para o merge" em `engineering-practices`: nenhuma regra se perde. A regra está em `docs/regras/R-QA.md:12` ("A suíte completa roda no CI do PR, obrigatório para o merge"), protegida como invariante em `tests/config.json:491`. O CLAUDE.md da fábrica e o check exigido `bateria` também a aplicam. A invariante da skill, "suíte inteira roda só no CI", continua no texto. A troca de "Roda só os testes afetados pelo diff" por "roda só os afetados" mantém o sentido.
- Guardas do diff: nenhuma. A mudança é texto de skill mais um teste, sem `if`/`die`/`raise` em código de controle, então não há mutante a declarar.
- Tamanho: zero linha de código fora de testes e documentação, dentro do H1.
- O PR tem fragmento em `changelog.d/` e não toca `CHANGELOG.md` nem a versão. Também traz medida e critério de reversão.

## Achados
- A1 (recomendado) tests/test_pre_envio_brief.py:223 · o nome `test_brief_esqueleto_e_skills_citam_a_forma_via` e a docstring ainda falam das skills, mas o teste agora cobre só o brief e o esqueleto; renomear para não confundir quem procura a cobertura das skills

## Parecer
Aprovado. O texto das duas skills agora é a linha que o `forge-check` aceita, e o teste novo prende as duas formas às regexes reais e falha nos dois mutantes. O corte de texto não afrouxa regra, porque a obrigatoriedade do CI para o merge mora em R-QA e é protegida como invariante. O corpo do PR ainda tem o checklist desmarcado, "O que não foi verificado" vazio e a linha-modelo `Rótulo: <...>`. É limpeza de texto do PR e não bloqueia.
- ci: 3fa1f73b7375a783e1119891119a795a7dd5f8f0 verde
- suíte: rc=0 módulos=tests.test_pre_envio_brief.ChecksForaDaLinhaDoCi (6 testes, OK); a suíte inteira veio do CI do head (run 49221021755, headSha 3fa1f73b, success, 10 partes `pass`)
- mutantes: 2 à mão (linha da base em qa-testing; `verde via <sha>` em engineering-practices), os dois mortos
