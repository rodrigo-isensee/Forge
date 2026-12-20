---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-hook-formas-seguras
commit: b0c31b3171c56acf06093a6511092fcefd7b56d4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (PR 1606, forma segura do texto só citado no hook conformidade, E1.3008)

1ª rodada, código b0c31b31. Li o diff inteiro contra a develop (5c7addc9): `hooks/conformidade.py` (+18 −3: `so_citado`, `nivel_da_linha` e a saída cedo do `destino_opaco`), os dois testes novos de `tests/test_hooks.py`, as duas specs de `tests/mutantes/` e o fragmento. Li também o código chamado: `expansao_por_palavra` (`hooks/conformidade.py:454-492`), `checar_escrita`, `alvos_da_escrita` e `expandir` (`:2286-2312`, `:2463-2515`). CI do head: todos os checks verdes, mutação das duas specs inclusa; só a `bateria (espera parecer)` pendente, que espera os pareceres. Os dois testes novos nesta cópia: OK.

- ci: b0c31b3171c56acf06093a6511092fcefd7b56d4 verde

Afrouxamento real: sim, na grafia, e nenhum na proteção. O hook passa a aceitar destino com `$` ou crase só entre aspas simples ou escapados no nível 0, que antes recusava como opaco (`hooks/conformidade.py:2394-2395`). O valor dessa palavra é o texto literal, e as regras do caminho já o conferiram antes (`:2297-2308`). Nenhuma recusa real passa sem ser forma segura (abaixo). O título com `afrouxa-regra` está correto; o rótulo é do dono (R-CONFORMIDADE).

## Gatilhos
Gatilhos: controle do Forge em hooks/ (hook de guarda conformidade, lê o comando do agente e decide); afrouxa a recusa R-CONFORMIDADE do destino opaco

## Achados

## Sondas

## Detalhe dos achados
Sem achado no delta. Rodei as sondas no harness do próprio teste (`rodar_dados`, projeto e HOME em pasta temporária, como `forge:tech-lead`), no hook do head e no da base 5c7addc9. O roteiro ficou no scratchpad do revisor. Abaixo, `CAT` é a substituição por crase que lê o arquivo `lista`, cujo conteúdo é um caminho no `.git`.

- **Recusas reais (o foco do brief).** Separei as recusas de Bash de 17 a 19/12 do corpus da medida com `$` ou crase entre aspas simples ou escapados (445 de 2119) e rodei cada uma nos dois hooks. Resultado: 12 passam a ser aceitas, nenhuma recusa nova, e 29 seguem recusadas com outra mensagem. Os 12 casos são todos script de `sed -i` entre aspas simples sobre arquivo literal do projeto ou do scratchpad, sem caminho protegido. É o mesmo número da medida do autor, agora reproduzido de forma independente.
- **Leitura de aspas fora de par.** A `expansao_por_palavra` não modela `$(…)` aninhado nem comentário. Por isso tentei a aspa fantasma: `"$(echo " 'CAT' " | xargs)"`, `true #'` + quebra, `$'\''`, crase com aspas duplas por dentro e heredoc sem aspas dado a `bash`, `sh`, `source` e `cat | bash`. Os dois hooks recusam tudo antes do `destino_opaco`, pela regra das aspas sem par ou do `#` que o hook não prova ser comentário. A divergência não chega ao `so_citado`.
- **Reavaliação.** Seguem recusados nos dois hooks: `eval`, `command eval`, `builtin eval`, `timeout 5 eval`, `sudo eval`, `bash -c '…'`, `trap '…'`, `find -exec sh -c`, `printf … | sh`, `echo … | bash` e heredoc com delimitador entre aspas dado ao shell. O texto deles é conferido no nível 1, em que `so_citado` devolve falso (`:2384`).
- **Passam só no head, todos literais:** `env sed -i s/a/b/ 'CAT'`, `exec sed …`, `case x in x) sed … 'CAT';; esac`, a crase escapada por barra fora de aspas e `sed … src/app.js 'CAT'`. Nenhum deles reparsa a palavra, então o arquivo gravado é o nome literal.
- **Caminho com `$` literal.** `'$HOME/../docs/security/x.md'`, com e sem `mkdir -p '$HOME'` antes, `'$PWD'/..`, `'$CLAUDE_PROJECT_DIR'/..` e os mesmos por `>`, `cp` e `tee`: os dois hooks dão o mesmo resultado. A palavra que a leitura não reproduz vale 2 (`.get(caminho, 2)`, `:2386`), e a mesma palavra também fora de aspas fica com o maior nível. Isso fecha os dois lados.
- **Estado.** `nivel_da_linha` acompanha `texto_da_linha` nas duas atribuições e volta com ele no `finally` (`:2768`, `:2775`, `:2819`). Com isso, o nível 1 não herda o 0.

Fora do delta: valem igual na base, e o PR não os muda. Vão como cartão ao dono do hook, sem bloquear este PR. Nestas formas, o hook aceita uma escrita cujo destino vem de `CAT`, que o shell avalia:
- `f() { eval "$@"; }; f sed -i s/a/b/ 'CAT'`
- `x=eval; $x sed -i s/a/b/ 'CAT'`
- here-string entre aspas simples dado ao `source /dev/stdin`, com `sed -i s/a/b/ CAT`
- `bash <<< "sed -i s/a/b/ 'CAT'"`
- `xargs -a lista sh -c 'CAT'`

O comando `e` do sed GNU, anotado pelo autor, também é anterior ao PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O afrouxamento é o desenho decidido pelo dono em 15/12 (opção A) e está declarado no título. Ferramentas: leitura do diff e do código chamado, sondas no harness do teste, replay do corpus da medida nos dois hooks e os dois testes novos. Faltam no PATH o scanner de segredos, o de workflows e o SAST (lacuna). O delta não traz segredo, dependência nem workflow.
