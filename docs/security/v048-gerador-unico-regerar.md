---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-gerador-unico-regerar
commit: 5ba407788f239e3da11bf1a53dad190c6a77f9d4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1103, E14.1125)

- ci: 5ba407788f239e3da11bf1a53dad190c6a77f9d4 verde

Escopo: só o diff contra a `develop` (Base-sha df18e74d): `bin/forge-testes` (o `--regerar` chama `scripts/gerar-derivados.py` do cwd; a lista fechada vem de `derivados()`), a docstring de `scripts/gerar-derivados.py`, os mutantes, o fragmento do changelog e a classe `Regerar` em `tests/test_testes_tocados.py`. A suíte inteira roda no CI (`gh pr checks 1103`: 23 pass, 5 skipping, run 46678897274 com `headSha` igual ao Revisar-sha); localmente rodei só a classe `Regerar` (17 testes, OK).

## Gatilhos
Gatilhos: guarda de escrita do envio (lista fechada de derivados, recusa de link, nunca arquivo de controle), execução de código do cwd

## Conferência
- Lista da ferramenta, não do cwd: `bin/forge-testes:1184` resolve `__file__` (segue o link do PATH) e `derivados()` (`:1207`) carrega a cópia da ferramenta como módulo de nome próprio, sem rodar o `main` dela; o cwd só é executado (`:1231`, `python -I`, stdin fechado). Teste `tests/test_testes_tocados.py:2422`. Cópia do plugin publicada traz o script (conferido no cache da 0.48.4).
- Escrita fora da lista sai 2 (`:1238`), inclusive arquivo ignorado e arquivo de controle declarado pela lista adulterada do cwd.
- Link no derivado ou na pasta dele recusa antes de rodar o gerador (`:1226`), agora para os dois derivados (o índice das fixtures é novo na lista).
- Falha ao carregar a cópia (ausente) cai em `OSError` e sai 2 (sem veredito), fechado.
- Sem segredo nem rede no diff.

Sondas executadas (todas no head, ferramenta = esta cópia, cwd = repositório temporário; script em `/tmp/claude-0/-workspaces-Forge/c4fe1717-e2f1-40b9-95a5-01b63e79d187/scratchpad/sonda.py`, apagado ao fim). Nenhuma prova bloqueante, por isso o bloco `## Sondas` fica vazio:
- gerador do cwd com `GERADORES` acrescido de `hooks/x` e escrevendo-o: rc 2, `escreveu fora da lista fechada (hooks/x)`.
- idem com `tests/config.json`: rc 2, `(tests/config.json)`.
- só `tests/hooks/` tocado e `docs/hooks-fixtures.md` como link para `docs/regras/r.md`: rc 2, `link simbólico em docs/hooks-fixtures.md`; o gerador não rodou (marca ausente) e o alvo ficou intacto.
- `docs` como link para outra pasta: rc 2, `link simbólico em docs`.
- gerador escreve `.forge/x` ignorado pelo git: rc 2, `(.forge/x)`.
- gerador grava `.git/hooks/pre-commit`: rc 0, não detectado. Comportamento igual ao da base (o `--regerar` da `develop` já roda `scripts/indice-forge.py` do cwd com a mesma fotografia pelo `git status`), fora do delta; o gerador do cwd é código do próprio autor, que ele já executa nos testes, sem ganho de privilégio. Vai como cartão (ver abaixo), não como achado.
- projeto sem `scripts/gerar-derivados.py` e `bin/` tocado: rc 1 `gerador vermelho`, igual à base com o índice ausente.

## Achados

## Sondas

## Detalhe dos achados
Cartão fora do delta (G1.2), informativo: a fotografia do `--regerar` não vê escrita dentro de `.git/` (hooks, config). Correção mínima, se o dono quiser: comparar o hash de `.git/hooks/` e `.git/config` antes e depois do gerador e sair 2 se mudou. Esforço P. Dono: autor do `bin/forge-testes`. Sem caminho de ataque além do código que o próprio autor já roda.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais em repositório temporário, a classe `Regerar`, `gh pr checks 1103`, `gh run view`. Falta no ambiente: o varredor de segredos (fora do PATH; diff sem credencial, sem impacto aqui).
