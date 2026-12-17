---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 2be91460d7105539cd820b7cc7bc0f1006de6222
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-selar-repositorio (PR 1558, revalidação E1.2554, volta 7)

Revalidação (H3) do review de 4b2b3c5 no head 2be9146, só o delta. Instância distinta do autor.

Delta lido (`forge-check parecer delta docs/reviews/v049-selar-repositorio.md`, intervalo 4b2b3c52..2be91460, domínio código e testes): `bin/forge-check`, `tests/mutantes/v049-selar-repositorio-6.json`, `tests/test_selo_repositorio.py`. De 4b2b3c52 a f84ef719 só entraram pareceres (2d814a3e, d80adc83 e f84ef719). O código do delta está todo em 2be91460.

## Parecer
Aprovado no domínio do review. Não há achado, nem bloqueante nem de formato extra: a correção principal pode entrar inteira.
- `FORMA_DE_SHELL["raiz"]` (`bin/forge-check:11390`) agora exige `/` ou `~` no primeiro caractere. A mesma forma serve à geração (`valor_de_shell_seguro("raiz")`) e ao molde da cópia do parecer (`:12379`), que a lê por `.pattern`. A fonte continua única. O lookahead do `..` em `:12379` continua válido, porque a classe nova está contida na antiga.
- Conferi os chamadores de `valor_de_shell_seguro("raiz", …)` (`:11409`, `:11678`, `:11845` e `:11964` a `:11973`). Todos passam um caminho absoluto: `realpath`, `os.path.join` sobre o `realpath` da home ou a cópia de `copia_sugerida`. Por isso o aperto não recusa nenhum valor que a geração produz.
- Os testes novos S15 (cópia `-f`) e `git -C -x` sem `Repositório:` exercitam o ramo de falha e não leem a fonte. Rodei `python3 -m unittest tests.test_selo_repositorio`: 49 casos, OK. Isso inclui o brief gerado sem edição, S1, S2, S7 a S15 e os testes do A2, A5, A6 e A7.
- A spec `tests/mutantes/v049-selar-repositorio-6.json` tem um mutante para a única linha de guarda mudada e aponta para os dois testes novos. `bin/forge-mutante --conferir --base f84ef719` diz que o trecho de cada spec do diff está no lugar. `--cobertura --base f84ef719` não acusou condição sem mutante. Não consegui rodar o mutante localmente: o semáforo da máquina recusou por carga (load1/nproc 1.00). Vale o job `mutação (specs do diff) (tests/mutantes/v049-selar-repositorio-6.json)`, verde no run 49857623506.
- O delta tem 1 linha de código, dentro do H1. O commit segue Conventional Commits.

- ci: 2be91460d7105539cd820b7cc7bc0f1006de6222 verde
Run `CI` 49857623506 em success, com os jobs de push na develop pulados.
