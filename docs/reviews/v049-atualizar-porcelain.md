---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-porcelain
commit: ca81313db045221924c8a412f2922e6bc4526082
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049 (PR 1280, forge-atualizar lê o porcelain -z, E1.716)

Diff contra a `develop` (Base-sha 3f1c3735) no head ca81313d: 4 arquivos, +60/-3. Código: `mudancas_nao_salvas` em `bin/forge-atualizar`, +13/-3 (dentro do teto H1, um comportamento só); o resto é teste, spec de mutante e fragmento do changelog.

- ci: ca81313db045221924c8a412f2922e6bc4526082 verde
- run 47603667142 com `headSha` igual ao commit e `conclusion: success`: suíte 1/10 a 10/10, bateria passos, python 3.14, verificações longas, instalação, teto de pulados, catraca conferência e árvore já provada, todos `pass`; pendente só `bateria (espera parecer)`, que espera os pareceres

## Achados
- A1 (bloqueante) bin/forge-atualizar:53 · regressão: com `-z` o git dá o nome cru, e `text=True` estoura `UnicodeDecodeError` em nome que não é UTF-8 válido (S1); antes o `core.quotePath` padrão o escapava em ASCII e a lista saía. Sugestão: `errors="surrogateescape"` (ou ler bytes) e um caso no teste
- A2 (recomendado) bin/forge_versoes.py:423 · `arquivos_alterados` lê o mesmo `--porcelain -z` sem pular a entrada de origem do renomeado: o nome velho entra aparado (`velho.txt` vira `ho.txt`). Um leitor único do `-z` em `forge_versoes`, usado pelos dois, fecha as duas cópias (cartão)

## Sondas
- S1 · repositório com `caf\xe9.txt` não versionado; `mudancas_nao_salvas(repo)` no head ca81313d · espera: lista com o arquivo (como o `git status --porcelain`, que dá `"caf\351.txt"`) · obtido: UnicodeDecodeError 'utf-8' codec can't decode byte 0xe9 in position 20

## Parecer
Reprovado por A1, que é ajuste de uma linha mais um caso de teste; o desenho está certo.

1. Escopo: o primeiro corte do cartão FORGE-ATUALIZAR-STATUS-PORCELAIN-PARSE (E1.710): renomeado e copiado pelo nome novo, nome com espaço ou aspas sem as aspas do git. O comando curto fica para outro corte, como o pedido diz.
2. Desenho: o `-z` é o caminho certo (nome exato, sem aspas nem barra), e pular a entrada seguinte quando `R` ou `C` aparece em qualquer das duas colunas cobre o renomeado no índice e na árvore. A chamada direta do git, e não `fv.git`, se justifica: o `strip` de `fv.git` comeria o espaço da coluna de status da primeira entrada (` M x` vira `M x`, e `[3:]` cortaria uma letra do nome). O ambiente é o mesmo do resto do arquivo: `fv.git` chama `subprocess.run(["git", "-C", projeto, ...], capture_output=True, text=True)` sem `env`, e a chamada nova é idêntica nisso. O código de saída do git segue ignorado, como antes (`_, texto = git(...)`).
3. Legibilidade: a docstring diz por que não usa `fv.git`; o comentário do `next` explica a ordem do `-z`.
4. Entradas: ver A1. Nome UTF-8 válido (`ação.txt`) melhora: antes saía escapado em octal, agora sai legível.
5. Segurança: nome hostil é do parecer do `security-engineer` (E1.718).
6. Custo: um subprocesso, como antes.
7. Testes: `test_renomeado_e_nome_com_espaco_ou_aspas_saem_com_o_nome_exato` commitado antes do conserto (edfe9126). Rodado na edfe9126: falha com `velho.txt -> novo.txt` e `"com espaco.txt"` na saída; no head, `tests.test_atualizar_tropecos` 8 OK. Mutantes da spec (`bin/forge-mutante --processos 1`): M1 morreu (linha 57), M2 morreu (linha 60); as duas guardas novas têm um mutante cada.
8. Front: não se aplica.
9. Commits: dois, teste vermelho e conserto, Conventional Commits em português; fragmento `changelog.d/v049-atualizar-porcelain.md` presente.
10. Sem mecanismo novo.
11. Os `assertNotIn` do teste procuram `->` e `"com espaco.txt"`, que a saída antiga tinha (conferido na falha da edfe9126).
12. Sem falso de `git` ou `gh`: o teste usa um repositório real.
13. Sem flag.

Rodado à mão, na cópia de revisão: o teste novo na edfe9126 e no head, e os dois mutantes declarados. Sem suíte completa (o CI do head basta).
