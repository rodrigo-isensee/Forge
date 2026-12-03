---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-hook-leitura-com-variavel
commit: 75ce958543c510acc39fcd5246ec2df4a037e86a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 HOOK-LEITURA-COM-VARIAVEL (E14.1371)

## Critério → teste → resultado
O brief não traz `CA-n`; as obrigações são as do foco (leitura liberada, escrita recusada, bash roda a linha liberada).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Leitura com variável da linha libera (5 fontes x 10 leituras + 4) | test_leitura_com_variavel_da_linha_libera | valor inerte, `;` e `&&` no início, `for`...`done` | passou |
| Toda escrita com variável segue recusada (5 x 20 + casos, agora com `&&`/`||` antes e `*_proxy`) | test_leitura_com_variavel_da_linha_recusa_toda_escrita | redirecionamento, `--output`, `sed -i/-e w`, push/merge, `$f` como programa, uso antes da atribuição, `..` no cache, proxy | passou |
| O bash roda só o que a prova libera | test_leitura_com_variavel_da_linha_nao_grava | disco intacto; exatamente 50 rodadas | passou (50 rodadas) |

## Volta 1 (delta 91cb3619..63845d00, forge-check parecer delta)
- QA A1 anterior (0 de 100 rodadas): o teste do bash roda fonte x (10 leituras + 20 escritas) + 2 abusos com `f=--output=a.md` herdado e exige exatamente 50 rodadas (5 x 10); suíte vazia derruba. Os 3 testes: unittest OK, 2,3 s.
- QA/segurança A2 (nomes *_proxy): NOME_DA_LINHA recusa por lookahead (hooks/conformidade.py:1090); https_proxy, no_proxy e for com proxy entram nas recusadas.
- Segurança A1 (&& e || antes da atribuição): a regex aceita só início ou `;` (hooks/conformidade.py:1102); a fonte `f=a.md && {}` segue liberada (início da linha) e `cd /r/wt; f=a.md` troca o `cd ... &&` sem perder cobertura; recusadas `grep -q z y && f=a; git diff $f` e a forma com `||`.
- Vermelho: N24 (volta o `&&` na regex) e N25 (tira o lookahead) desfazem exatamente o conserto e ambos morreram; bin/forge-mutante nas duas specs com --base 91cb3619: 25 de 25 morreram (N2 ajustado ao novo trecho, morreu em :1090; N19 por erro com o controle verde). O forge-testes --vermelho do módulo inteiro passou do prazo da rodada: sem veredito, não usado como prova.
- Nenhuma escrita ficou menos protegida: o diff só estreita (tira `&&` como ponto de atribuição, soma o veto de *_proxy); nada liberado a mais.
- ci: 63845d00529efd05fbff0e1cf9ee748553fea810 verde via a555c58a9f261fc98c9b64ab49e8e5fdf8f6efe7

## Volta 2 (delta 63845d00..75ce9585, forge-check parecer delta; sem o que veio da develop)
- hooks/conformidade.py:1136: `palavras[1:2] == ["gh"]` virou `"gh" in palavras[1:2]`, mesma semântica (lista de 0 ou 1 palavra), sem literal de lista para o teste de rede. Nada liberado a mais.
- Mutante N10 (spec atualizada: `de` segue o texto novo, `para` `palavras[1:2]` solto): `bin/forge-mutante ... --ids N10` na 75ce9585: `N10 · morreu · hooks/conformidade.py:1136`. O teste que o mata, test_leitura_com_variavel_da_linha_recusa_toda_escrita, passa na 75ce9585 sem mutante (unittest OK).
- tests/apoio_volta_unica.py: MEDIDA_DO_CORPUS interpretador 6722984 = 6720593 (GRUPO-B, +553) + 2391; a conta bate com a prova em tests/provas/v0479-corpus-custo.md (conflito da junção resolvido sem perder nenhuma das duas medidas). Subprocessos 6047 e execuções 557 inalterados.
- Os commits seguintes a 75ce9585 só tocam pareceres de review.
- ci: 75ce958543c510acc39fcd5246ec2df4a037e86a verde
