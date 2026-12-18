---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-estado-sem-tmpdir
commit: e1be4bb1efcb9ce2cb321643e842e44509213314
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049 (E1.2686, PR 1580, skill esperar-estado sem a receita com TMPDIR)

## Achados
- A1 (bloqueante) tests/test_forge.py:8292 · Tirar a esperar-estado do DESCRICOES derruba a checagem do arquivo inteiro contra `$TMPDIR` solto; o test_formas_do_recuo novo só olha a linha do XDG_CACHE_HOME. Sonda S1: verde no head, vermelha na base. Volte a recusar `$TMPDIR` no arquivo todo (fora da frase de descrição da linha 39)

## Sondas
- S1 · linha "Pasta do log, se faltar: `$TMPDIR/forge`." após skills/esperar-estado/SKILL.md:36; TmpdirComRecuo e test_pq_sem_variavel_skills · espera: falha, como na base 1e30b979 · obtido: head OK; base FAILED em test_nenhum_tmpdir_sem_recuo

## Parecer
Reprovado. **afrouxamento real: sim** (parcial: uma guarda do arquivo inteiro passou a valer para uma linha só).

O que confere:
- Receita nova sob o hook, rodada pelo `decidir` de `tests/test_pq_sem_variavel_skills.py` (hook `conformidade` de verdade, papel tech-lead, ambientes forge e projeto): `XDG_CACHE_HOME=/tmp/claude-0/s/abc123/scratchpad gh pr create ...` deu rc=0 nos dois; `gh pr view` e `gh pr checks` com o mesmo prefixo, rc=0 nos dois. A forma antiga `XDG_CACHE_HOME=${TMPDIR:-/tmp} gh pr create ...` deu rc=2 no projeto (R-CONFORMIDADE, `${` com ação crítica). Então a troca na skill corrige mesmo o problema descrito no fragmento do changelog.
- O mutante declarado da esperar-estado em `tests/mutantes/tmpdir-com-recuo.json` (guarda em skills/esperar-estado/SKILL.md:36, que volta a forma `${TMPDIR:-/tmp}`) morre; os mutantes da checagem-do-brief e do agile-coach também morrem (`bin/forge-mutante`, 1 processo). `--cobertura --base 1e30b979` não acha condição sem mutante (só a spec editada) e `--conferir` diz que os trechos estão no lugar.
- Testes do diff rodados no head (TmpdirComRecuo, test_pq_sem_variavel_skills, test_esperar_estado, test_comandos_gh_dica): 36 OK.
- Commits: dois, Conventional Commits em português, com o ID da etapa; o fragmento em changelog.d está presente; tamanho bem abaixo do teto H1 (só texto e teste).

O afrouxamento (A1): na base, `test_nenhum_tmpdir_sem_recuo` lia a `skills/esperar-estado/SKILL.md` inteira e recusava qualquer `$TMPDIR` sem recuo fora da frase de descrição. O PR tira o arquivo da lista porque a skill não traz mais `${TMPDIR:-/tmp}` (o `assertIn` do recuo quebraria) e põe no lugar só `re.findall(r"XDG_CACHE_HOME=\S*\$", ...)`. Linha de comando com `$TMPDIR` continua coberta por `test_pq_sem_variavel_skills`, que roda o hook. Trecho em prosa (crase sem espaço, que esse teste trata como trecho e não como comando) ficou sem guarda nenhuma, e S1 prova isso. O texto novo da skill é mais estrito que o antigo (nada de TMPDIR), então o teste tem que acompanhar: no `test_formas_do_recuo`, tire a frase da linha 39 (`(sem `$TMPDIR` nem `$?` sem aspas,`) e confira `re.findall(r"\$\{?TMPDIR\b", resto) == []`. Põe também esse teste na lista do mutante da esperar-estado, se for o caso. Correção de uma linha; quem corrige é o autor.

O que a catraca avisou (valor esperado trocado no teste e no mutante da esperar-estado) não é afrouxamento por si só: o valor esperado acompanha o texto novo e o mutante novo morre. O afrouxamento real está na entrada que saiu da lista DESCRICOES.

- ci: e1be4bb1efcb9ce2cb321643e842e44509213314 verde
Run 50185193093 e catraca 50185306728 no head e1be4bb, todos pass; só a `bateria (espera parecer)` está pendente, esperando o parecer.
