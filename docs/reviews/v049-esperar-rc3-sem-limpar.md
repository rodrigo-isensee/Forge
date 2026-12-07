---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-rc3-sem-limpar
commit: 2b1f62e13e57a59acee9b2871b27f390118bf2cd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.776, PR 1287, item E1.774)

- ci: 2b1f62e13e57a59acee9b2871b27f390118bf2cd verde

## Achados
- A1 (recomendado) skills/esperar-estado/envio-longo.md:13 · a lista de códigos do forge-fechar omite o 5 (CI da develop não verde depois do merge, FECHAR-ESPERA-CI-DEVELOP no --help); quem lê só o detalhe não sabe que 5 já integrou e pede o conserto da develop.
- A2 (recomendado) skills/esperar-estado/envio-longo.md:20 · a forma com TMPDIR=$(mktemp -d) só é conferida pelo texto (endswith); um teste que execute essa linha, como o LacoDoLog faz com a da SKILL.md, provaria o rc real também nela.

## Parecer
Aprovado no head 2b1f62e1.

O que muda: o embrulho do envio longo passa de `&& echo rc=0 || echo rc=1` para `; echo "rc=$?"`, nas duas formas (SKILL.md:41 e envio-longo.md:20), e o texto passa a ler o 3 do forge-fechar como sucesso com pendência. Faz o que o E1.774 pede, nem mais: a saída 3 do `--sem-limpar` deixa de virar `rc=1`.

Conferido:
- Hook `conformidade` com a forma nova, como sessão do Forge (CLAUDE_PROJECT_DIR na raiz): `git push origin <branch> > <log> 2>&1; echo "rc=$?" >> <log>` sai 0; a forma com `TMPDIR=$(mktemp -d)` sai 0; o `$?` sem aspas sai 2 ("o hook não modela"). A frase "sem `$?` sem aspas" da SKILL.md:39 descreve o hook como ele é (ADR 0011, emenda H1-1, já com fixtures em tests/hooks/conformidade/).
- Códigos do forge-fechar citados no detalhe (0, 1, 3, 4, 6) batem com o `--help`; o 5 falta (A1, recomendado, a SKILL.md manda ler o `--help`).
- Teste de comportamento: `LacoDoLog.test_envio_com_saida_3_mostra_rc_3` executa a linha real da SKILL.md com git falso saindo 3 e lê `fim=rc=3`. Mutante declarado em tests/mutantes/pn5-espera-envio.json, guarda da SKILL.md:41 (troca o `$?` por 1 fixo): morreu no head.
- Testes afetados (FORGE_SUITE_PROCS=1): tests.test_esperar_estado e tests.test_forge.TmpdirComRecuo, 22 testes, OK.
- Fragmento em changelog.d/ presente; CHANGELOG.md não tocado. Commits em Conventional Commits, mensagem clara.
- Os embrulhos META85 de stacks/*/pronto.md seguem com `rc=0|rc=1`: outro consumidor (forge-check entrega), fora do item.
- CI do head 2b1f62e1 (run 47819749282): todos os checks concluídos verdes; pendente só `bateria (espera parecer)`, que espera este parecer.
