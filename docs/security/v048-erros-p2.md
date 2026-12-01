---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p2
commit: 6832664e624870159f694ec48dae93de79d4346b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1102, P2 do aprendizado com os erros, E14.1057), 1ª rodada

Escopo: o diff contra a develop (df18e74d..6832664e); no domínio, `bin/forge_erros.py` (`_git`, `erros_abertos`, `_trocar_o_quadro`, `ao_anotar`, `armadilhas`, `conserto_sem_vermelho`). Testes e specs de mutante lidos só como prova.
- ci: 6832664e624870159f694ec48dae93de79d4346b verde

CI: `gh pr checks 1102` (run 46663563483 no head 6832664e): suíte 1/10 a 10/10, baterias, instalação e catraca em pass; só `bateria (espera parecer)` pendente, à espera dos pareceres. Rodado aqui: `python3 -m unittest tests.test_forge_erros` (43 OK) e a S1.

Gatilhos: controles-do-forge (portão do conserto com vermelho, regra 2 de `docs/arquitetura/erros-pela-ferramenta.md`), entrada-nao-confiavel (quadro, histórico e diff lidos), escrita do quadro sob trava

## Achados
- A1 (bloqueante) bin/forge_erros.py:270 · `git diff` sem `--text`: um `.gitattributes` do próprio PR com `<arquivo> -diff` (ou um NUL no início do arquivo) faz o diff sair "Binary files differ" e a marca `conserta:` acrescentada some do portão; `conserto_sem_vermelho` devolve [] sem a linha do QA (S1).

## Sondas
- S1 · repo temporário: develop com `ERRO-PROVA-1` em Pronto para fazer; branch feat (checada) acrescenta `.gitattributes` `tests/evals/x.py -diff` e `tests/evals/x.py` com `# conserta: ERRO-PROVA-1`; `conserto_sem_vermelho(r,'develop','feat',None)` · espera: motivo `falta no parecer de QA` · obtido: []

## Detalhe dos achados
**A1.** Evidência: `bin/forge_erros.py:270-271` (opções do `git diff`) e o laço de `:276-284`, que só vê marcas em linhas `+`. O git lê os atributos da árvore de trabalho; no CI, a árvore é o head do PR, então o autor controla o `.gitattributes` que vale para o diff dele. Controle da S1: a mesma branch sem o `.gitattributes` dá o motivo `falta no parecer de QA ... recuso`; com `--text --no-textconv`, a linha `+# conserta: ERRO-PROVA-1` volta ao diff. Arquivo com NUL nos primeiros bytes também sai como binário (conferido).
Caminho de ataque: o agente que quer tirar o cartão de erro do caminho sem o teste vermelho põe a marca num arquivo marcado `-diff` e passa no portão do `cmd_pr` (P6). Num 2º PR, que só mexe no `.gitattributes` e não acrescenta linha com marca, tira o atributo. A partir daí, o `git grep` de `armadilhas` (`:252`) e o `--sincronizar` do P3 (desenho: `git grep -l`, que já lista o binário) veem a marca na develop, e o cartão sai das armadilhas e vai a Pronto sem a prova do vermelho. Hoje o `git grep -o` de `:252` esconde a marca de binário, e por isso a armadilha não some no 1º passo.
Severidade: média (burla do controle de processo; sem dado nem segredo). Correção mínima: em `:270`, acrescentar `--text` e `--no-textconv` às opções do `git diff`. Em `:252`, acrescentar `--text` (`-a`) ao `git grep`, para que o portão e a leitura da develop vejam o mesmo conteúdo. Teste de abuso: o cenário da S1 (marca sob `.gitattributes -diff` e marca em arquivo com NUL) tem de recusar. Esforço: P. Dono: o autor do P2 (`tech-lead`, E14.1057).

Conferido sem achado:
- **Título e histórico (injeção):** o título (`:222-223`) vem só da classe (filtrada contra `CLASSES` em `:204`), da contagem, da data e do catálogo, sem `;=|·`. O `pedido` só entra se casar `PEDIDO_DO_ATRIBUTO`. A Obs. (`:225`) só leva classe e contagem. A linha do `historico.md` (`:236`) é montada com os mesmos atributos. `armadilhas` devolve só `ID · evita: <catálogo>` (`:259`), e o ID sai de `CARTAO_DE_ERRO.fullmatch`. Teste: o `IGNORE` de `tests/test_forge_erros.py:329`.
- **Chamada do git:** `_git` (`:171-174`) tira todas as `GIT_*` (inclusive `GIT_CONFIG_PARAMETERS`) e tem timeout de 60 s. `merge-base` e `diff` levam `--end-of-options` antes de `base` e `ref`. O `diff` fixa `--no-ext-diff`, `--no-color`, `--no-renames` e os prefixos, e nome citado pelo git não casa a linha do QA, então recusa. O `grep` usa `-e` e `--`. Configurações perigosas (`diff.external`, `textconv`, `fsmonitor`) exigem escrita no `.git/config` ou no da estação, fora do alcance do PR. O `--no-textconv` de A1 fecha a variante por defesa em profundidade.
- **Git que falha:** `conserto_sem_vermelho` recusa (`:266-274`) em código diferente de zero, em `OSError` e em timeout. `armadilhas` devolve [] (`:251-256`), como manda o desenho para o hook, que é informativo.
- **Escrita do quadro:** a trava do quadro, a leitura estrita (com recusa de link simbólico) do `KANBAN.md`, a recusa de `historico.md` como link simbólico, e o temporário na mesma pasta com `os.replace` e limpeza em erro (`:187-197`). A janela entre `is_symlink` e o append é local, só de quem já escreve na pasta.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. A confiança na linha `conserto:` declarada pelo QA é a decisão R2 do desenho, fora deste PR.
Ferramentas: varredura de segredos e SAST não estão no PATH desta estação (lacuna registrada). O diff não traz credencial nem configuração.
