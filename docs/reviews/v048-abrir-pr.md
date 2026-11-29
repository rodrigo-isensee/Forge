---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr
commit: c1f81d6b5f007e360057a026c95dd074a4c5109b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 (forge-abrir-pr, O2-ABRIR-PR-UNICO PR1, revalidação da volta 1, E14.185)

## Achados
- A4 (bloqueante) tests/test_forge_abrir_pr.py:40 · o bare novo do setUp (`git init --bare` do origin) não passa por `remoto_sem_manutencao` (tests/ambiente_git.py:50); o CI do head fica vermelho em test_ambiente_git (suíte parte 3/5), reproduzido local. Chame `remoto_sem_manutencao(self.origem)` logo após o init.

## Revalidação por delta (volta 1, `c1f81d6b`)
- **Delta lido** (`forge-check parecer delta docs/reviews/v048-abrir-pr.md`, intervalo `d0727d1b..c1f81d6b`, domínio código e testes): `bin/forge-abrir-pr` (+22 -5), `tests/test_forge_abrir_pr.py` (+61 -9), `tests/mutantes/v048-abrir-pr.json` (M6 ajustado ao `if cod:` separado) e `tests/mutantes/v048-abrir-pr-2.json` (M9 a M13, novo). Os pareceres de QA e segurança do intervalo são de outros papéis.
- **A1 (review e segurança), resolvido:** o gh recebe `--body-file -` com `input=corpo`, o mesmo texto que a catraca `pr-texto` conferiu (bin/forge-abrir-pr:81, 101, 108); `--corpo -` sai 2 sem gh (:70-71). O teste de subpasta põe um corpo reprovado na raiz e o válido em `sub/` e confere o stdin gravado pelo gh falso igual ao conferido; o teste do traço deixa um arquivo `-` e um stdin reprovado e exige rc=2 sem chamada ao gh.
- **A2 (segurança), resolvido:** `conferir_remoto` (:54-61) lê `git ls-remote origin refs/heads/<ramo>`, casa a ref pelo nome inteiro e exige a lista igual a `[HEAD]`; senão é falta (sai 1 sem gh). O teste cobre a branch ausente no origin com uma ref `refs/heads/a/refs/heads/melhoria/x` que termina igual e aponta o HEAD (mata o `endswith`, M12) e o push pendente (M11).
- **A1 do QA, resolvido:** `test_catraca_roda_sem_github_token` passa `GITHUB_TOKEN` e o contexto de PR com proxy morto (sem rede nem custo, `R-CUSTO`) e exige que a catraca não cite a API; M13 morre.
- **A2 e A3 do review, resolvidos:** `if cod:` logo após o rev-parse, com teste fora de repositório (M10); linhas em branco extras removidas.
- **Novo no delta (A4):** o origin bare entrou no setUp desta volta para provar o A2 da segurança, sem a configuração do remoto que `tests/test_ambiente_git.py` exige de todo bare dos testes.

## Verificação
- ci: c1f81d6b5f007e360057a026c95dd074a4c5109b vermelho (run 46213363910, `suíte (python 3.12, parte 3/5)` fail: `test_ambiente_git.LeituraEstatica.test_todo_repositorio_bare_recebe_a_configuracao_no_remoto (modulo='test_forge_abrir_pr.py')`)
- reprodução local do A4: `python3 -m unittest tests.test_ambiente_git.LeituraEstatica.test_todo_repositorio_bare_recebe_a_configuracao_no_remoto` · `FAILED (failures=1)`, mesmo módulo.
- teste do item: `python3 -m unittest tests.test_forge_abrir_pr` · `Ran 11 tests` / `OK`.
- mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-abrir-pr.json tests/mutantes/v048-abrir-pr-2.json` · 13 `morreu` (M1 a M13); `--cobertura --base c6edfe25` sem guarda descoberta.
- tamanho (H1): 116 linhas de código no bin, um comportamento.

## Parecer
Reprovado por A4. O delta fecha os bloqueantes da 1.ª rodada (A1 de review e segurança, A2 da segurança, A1 do QA) e as recomendações A2 e A3 deste review, cada guarda nova com teste do ramo de falha e mutante morto; o falso do gh confere o argumento inteiro e o stdin, e o falso do remoto é um bare real, sem prefixo nem substring (item 12 do checklist). Falta só o A4, que deixa o CI do head vermelho: uma linha no setUp (importar e chamar `remoto_sem_manutencao`), a cargo do autor; na volta, revalido só esse delta com o CI verde.
