---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-hook-leitura-com-variavel
commit: 91cb36195ab80d3c0894d07af489096f6ba3c4e1
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 HOOK-LEITURA-COM-VARIAVEL (E14.1371)

## Achados
- A1 (bloqueante) tests/test_hooks.py:3036 · o teste que roda no bash só roda ESCRITAS liberadas: são 0 de 100 linhas, nada roda e passa vazio. As 50 LEITURAS liberadas nunca vão ao bash, e falta guarda de mínimo (skill qa-testing); o brief pede o bash em cada linha liberada.
- A2 (recomendado) hooks/conformidade.py:1089 · nome minúsculo livre libera `https_proxy=http://x:80; gh pr view 1` e `http_proxy=...; git log -1`: Go e git leem proxy em minúsculo, então o destino da leitura muda; o comentário supõe minúsculo inerte. Vetar `*_proxy`.

## Critério → teste → resultado
O brief não traz `CA-n`; as obrigações são as do foco (leitura liberada, escrita recusada, bash roda a linha liberada).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Leitura com variável da linha libera (5 fontes x 10 leituras + 4) | test_leitura_com_variavel_da_linha_libera | valor inerte, `;` e `&&`, `for`...`done` | passou |
| Toda escrita com variável segue recusada (5 x 20 + 31 casos) | test_leitura_com_variavel_da_linha_recusa_toda_escrita | redirecionamento, `--output`, `sed -i/-e w`, push/merge, `$f` como programa, uso antes da atribuição, `..` no cache | passou |
| O bash roda só o que a prova libera | test_leitura_com_variavel_da_linha_nao_grava | disco intacto | passou vazio (0 linhas rodadas): A1 |

## Cenários e resultado real
- Head conferido: HEAD = 91cb3619 (a cópia nasceu na base e foi posta no FETCH_HEAD). Autor: PQ do autor, sem rerrodar a suíte; sem PR, sem afirmação de CI verde.
- Os 3 testes novos: `python3 -m unittest` nos três, 3 testes OK em 0,5 s.
- Mutantes (`bin/forge-mutante` nas duas specs, --processos 4): 23 de 23 morreram; N19 morreu por `(erro)` com o controle verde. Cobertura `--base e1d3c728`: toda condição mudada tem mutante declarado.
- Sondagem própria (40 linhas contra `leitura_com_variavel`): recusados `--git-path`, `--absolute-git-dir`, `--output=$f`, `sed -n 1,5pw`, atribuição repetida, `export` duplo do cache, `cache/..`; liberados só leituras (`gh ... --web`, `--template`, `--log`, `git log -S`). Única brecha: A2.
- Nenhuma escrita ficou menos protegida nas linhas sondadas: as fontes novas só liberam o que o leitor já liberava, com valor inerte.
- Nota do autor (timeout das fixtures pesado/mesma-sessao-libera): o diff toca só `leitura_com_variavel` em `hooks/conformidade.py`; as fixtures são do hook de trava de recurso, fora do diff.
