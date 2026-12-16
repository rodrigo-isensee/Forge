---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 4b2b3c5265ca1936bc85148c0be0879852b2325d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-selar-repositorio (PR 1558, revalidação E1.2554, volta 6)

Revalidação (H3) do review de 6af0842 no head 4b2b3c5, só o delta. Instância distinta do autor.

Delta lido (`forge-check parecer delta docs/reviews/v049-selar-repositorio.md`, intervalo 6af08427..4b2b3c52, domínio código e testes): `bin/forge-check`, `tests/mutantes/v049-selar-repositorio-4.json`, `tests/mutantes/v049-selar-repositorio-5.json`, `tests/test_selo_repositorio.py` (commits c9049240, 6be999d8 e 4b2b3c52; d2eb2cbf, 3037cc02, d39344ad e e5427caa são pareceres).

## Parecer
Aprovado no domínio do review.
- O A3 (mutantes órfãos do `-4.json`) foi resolvido. Os dois mutantes realinhados do `-4.json` agora apontam para as linhas novas de `molde_da_copia_do_parecer`: a forma da cópia (`bin/forge-check:12381`) e o `git -C` sem `Repositório:` (`:12380`). O `-5.json` ganhou um mutante novo para o `..` (`:12379`). `bin/forge-mutante --conferir --base e5427caa` diz que o trecho de cada spec do diff está no lugar. `--cobertura --base e5427caa` não acusa condição sem mutante. Os quatro mutantes das linhas 12379 a 12381 morreram. O AR-12 subiu para 6 com a âncora em `tests/mutantes/v049-selar-repositorio-4.json:26`.
- O molde agora usa a mesma `FORMA_DE_SHELL['raiz']` da geração (`valor_de_shell_seguro("raiz")`) e recusa `..` com um lookahead. Os dois trechos variáveis param na crase ou no espaço, e o lookahead não lê o texto literal que vem depois. A retrorreferência mantém o mesmo caminho nas duas ocorrências. A forma continua com uma fonte única, sem lista nova de grafias.
- Os testes novos S13 (`;#`), S14 (`$(...)`), `git -C` com `;#` sem `Repositório:` e a cópia com `..` reprovam. Eles exercitam o ramo de falha e não leem a fonte. Rodei `python3 -m unittest tests.test_selo_repositorio`: 47 casos, OK. Isso inclui o brief gerado sem edição, S1, S2, S7 a S12 e os testes do A2, A5 e A6.
- O delta tem cerca de 8 linhas de código, dentro do H1. Os commits seguem Conventional Commits.

O novo A7 da segurança (S15, cópia que começa com `-`, em `bin/forge-check:12379`) é da segurança (`R-SEGURANCA`) e bloqueia pelo parecer dela. Não refaço essa análise aqui.

- ci: 4b2b3c5265ca1936bc85148c0be0879852b2325d verde
Run `CI` 49843001203 em success, com os jobs de push na develop pulados.
