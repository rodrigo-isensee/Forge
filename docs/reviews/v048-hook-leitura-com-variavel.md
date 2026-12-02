---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-hook-leitura-com-variavel
commit: 63845d00529efd05fbff0e1cf9ee748553fea810
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-02
---
# Review: v048, HOOK-LEITURA-COM-VARIAVEL (E14.1371), volta 1, etapa E14.1413

## Parecer
Aprovado no head 63845d00, só o delta da volta 1 (H3, R-REVIEW). Delta lido: `forge-check parecer delta docs/reviews/v048-hook-leitura-com-variavel.md`, intervalo 91cb3619..63845d00, no domínio `hooks/conformidade.py`, `tests/test_hooks.py` e as duas specs de `tests/mutantes/`.

O conserto cobre os três pedidos dos pareceres anteriores:
- segurança A1 (`hooks/conformidade.py:1102`): a atribuição conta só depois do início ou de `;`; `&&` e `||` antes dela recusam a linha.
- segurança A2 (`hooks/conformidade.py:1090`): `NOME_DA_LINHA` recusa `*_proxy` por lookahead.
- QA A1 (`tests/test_hooks.py`): o teste no bash roda fonte × (leitura + escrita) mais dois abusos, com `f=--output=a.md` herdado do ambiente, e exige exatamente as 50 leituras rodadas.
O N2 foi ajustado ao novo texto da linha.

Nenhuma escrita ficou menos protegida: o delta só estreita a regex da fonte (`;|&&` passa a `;`) e o nome aceito. A fixture `cd /r/wt && f=a.md` passou a `cd /r/wt; f=a.md` porque a forma antiga agora é recusada. Sondei a função com `python3 -I` e estas entradas, todas recusadas: `if false; then :; f=a.md; fi`, `while false; do :; f=a.md; done`, `false && { :; f=a.md; }`, `case ... ;; esac`, `false &&\nf=a.md`, `all_proxy=`, `ftp_proxy=` e `HTTPS_PROXY=`. Estas continuam aceitas: `f=a.md; git diff $f`, `f=a.md && git diff $f` e `x=1; f=a.md; git diff $f`.

Verificadores, rodados por mim no diff:
- `bin/forge-mutante --cobertura --base 91cb3619`: nenhuma condição sem mutante, só "spec editada" nas duas specs.
- `bin/forge-mutante --base 91cb3619 --processos 1 --ids N2,N24,N25`: os três morreram (N2 e N25 em `:1090`, N24 em `:1102`).
- Teste de falha sem o conserto: o N24, aplicado à mão, derruba sozinho `test_leitura_com_variavel_da_linha_nao_grava` (`AssertionError: 51 != 50 : só as leituras rodam`). A árvore foi restaurada depois.
- Os 6 testes do item (`-k leitura_com_variavel -k fixtures_da_leitura`): OK.

Práticas: nomes e comentários dizem o porquê, com a etapa citada. O código mudou em +9/-8 linhas, dentro do teto H1. Os commits seguem Conventional Commits, um comportamento cada. Os recomendados A1 e A2 da 1.ª rodada ficam como cartões; não fazem parte deste delta.

Suíte: a branch ainda não tem PR. A suíte inteira fica para o CI do PR, e este parecer não afirma CI verde. Na integração, o título do PR leva `[afrouxa-regra]`, como na 1.ª rodada.
