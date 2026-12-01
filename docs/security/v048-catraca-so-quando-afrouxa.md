---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-catraca-so-quando-afrouxa
commit: 9ae86dd17f484e215ad04fbf33de0bb6466180ca
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1101, catraca pede o rótulo só quando afrouxa, revalidação da volta 1, E14.1102)

Revisor: security-engineer, não o autor. Volta por delta: lido só o `forge-check parecer delta` deste parecer (`3b2086bf..9ae86dd1`; no domínio, `tests/catraca.py` e `tests/test_catraca_so_quando_afrouxa.py`). A rodada anterior fica no git.

- ci: 9ae86dd17f484e215ad04fbf33de0bb6466180ca verde
- Teste de abuso rodado localmente no head: `tests/test_catraca_so_quando_afrouxa.py`, 26 testes, OK.

Gatilhos: controle do Forge (`tests/catraca.py`, núcleo de PROTEGIDOS), regra de bloqueio da catraca, leitura de status e comentário pela API no CI.

## Achados anteriores
- A1 (bloqueante) corrigido: `DINAMICOS` (`tests/catraca.py:1355`) soma a lista inteira pedida (leitura de arquivo, processo, reflexão), contada por ocorrência em `:1407`; o docstring diz o que a cerca cobre. S1, S2 e S3 rodadas de novo no head, na forma do parecer anterior (harness do teste, base com `import subprocess`): as três pedem o rótulo. Viraram o `test_a9_guarda_lida_rodada_ou_por_reflexao_pede_o_rotulo` (`tests/test_catraca_so_quando_afrouxa.py:319`), com `getattr` sobre `subprocess`, `read_text` e `json.load` a mais.

## Mudança de desenho: `origem_do_parecer` (`tests/catraca.py:1419-1430`)
O status vale no head ou num ancestral de 1.º pai cuja árvore difere da do head só em `docs/reviews/`, `docs/qa/`, `docs/security/`; o 1.º commit com outro arquivo encerra a busca (`:1426`); entre os válidos, vale o mais novo da conta aceita (`:1430`); o `conferir` da base exige `commit:` igual à origem e o comentário no PR (`:1447`). A comparação é de árvore contra o head, não de commit contra pai: o conteúdo de `DIA_A_DIA` na origem é o do head. Mais estrito que o meu desenho; o texto do C8 mudou e atualizei o desenho (`docs/security/catraca-rotulo-so-afrouxa.md`: o 2.º item de "O que a mudança não pode abrir", A9 e A12).

Ataques rodados no harness do teste (sondas temporárias, apagadas), resultado no head:
- Parecer forjado em `docs/security/` sem status, ou com o status `reprovado` da conta aceita: rótulo pedido. Status `aprovado` de outra conta no head sobre o `reprovado` aceito: rótulo pedido. `reprovado` mais novo no head depois do `aprovado` na origem: rótulo pedido.
- Symlink e gitlink em `docs/security/` depois do status: rótulo pedido (modo fora de `MODOS_COMUNS` no diff contra a base).
- Merge que traz `hooks/conformidade.py` afrouxado; status só no 2.º pai; `merge -s ours` com o 1.º pai afrouxado: rótulo pedido. Merge que só traz pareceres, e `merge -s ours` cuja árvore é a da origem: dispensa (conteúdo igual ao revisado).
- Rename para fora e para dentro das pastas, `docs/Security/` (caixa), `docs/devops/`, e afrouxar e desfazer depois do status: rótulo pedido (o 1.º commit fora das pastas encerra a busca).
- Arquivo que não é parecer (`.py`, `.json`, executável) e aceite em `docs/security/aceites/` depois do status: dispensa mantida. Sem caminho de ataque: a dispensa só tira a "mudança em" de `DIA_A_DIA`, cujo conteúdo é o revisado; esses arquivos passam pelas outras regras da catraca, e nem `hooks/conformidade.py` nem `bin/forge_tamanho.py` leem do repositório o conteúdo dessas pastas para decidir (o hook só registra o sha256 do parecer gravado, `hooks/conformidade.py:4321-4333`); passar a lê-lo seria `open` ou `read_text` novo, que a cerca A9 conta.
- Sem status nas 50 primeiras origens, ou a API que falha: o `max` vazio levanta e a exceção devolve as violações (falha fechada).

## Riscos aceitos e ferramentas
Sem riscos aceitos. Ferramentas: leitura do delta, a suíte nova rodada localmente e sondas sobre o harness do próprio teste (apagadas depois). `gitleaks`, `zizmor` e `actionlint` não se aplicam (nenhum workflow nem segredo no delta).
