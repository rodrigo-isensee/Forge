---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-sem-merge-clone-marcado
commit: 885df3ce69a42b0df6284059644f20a7d0bace75
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, limpeza sem merge aponta a marca do clone (E900.489 e E900.504, PR 1819)

Segunda rodada. Delta lido: 4a8124e89c9f1f9eb01f67826fa448f8f2aa4fd9..885df3ce69a42b0df6284059644f20a7d0bace75. A primeira rodada aprovou o resto do código, no commit 36a9c7a776926f2045377b85008cefa7c0c6a563.

## Achados anteriores
| Achado | Situação no delta |
|---|---|
| Review A1, QA A1 e segurança A1: marca e arquivo novo, saía só o `ls-files -v` | Fechado. O status sai sempre e, com marca, também o `ls-files -v`. O teste do caso misto cola as duas linhas num shell e vê o arquivo novo, o do stage e o marcado. |
| QA A2: o `continue` da cópia apagada sem mutante | Fechado. Mutante declarado em `tests/mutantes/v052-fechar-sem-merge-clone-marcado.json`, com teste próprio, verde no CI. |
| QA A3 e segurança A2: clone preso só por arquivo ignorado, status sem `--ignored` | Fechado. O status sugerido leva `--ignored`; o teste cola a linha e vê o ignorado. |

## A linha trocada em tests/test_fechar_limpar_clone.py
Não afrouxa. O valor esperado ganhou `--ignored` e mais nada mudou no teste: continua a comparar a linha inteira, com o prefixo protegido, a pasta, `--ignore-submodules=dirty` e o fim de linha, e continua a exigir que o paginador e o fsmonitor não rodem. O valor antigo não pode ficar, porque a opção nova entra no meio do texto comparado. A catraca acusa qualquer troca de valor esperado; o rótulo é decisão do dono.

Afrouxamento real: não.

## O que mais foi conferido
- **O que é apagado não muda.** O delta não toca a chamada do `forge-copia limpar`; só o texto da pendência, depois da recusa.
- **Filtro na config da cópia, com marca (sonda).** Saem a leitura dos filtros, no lugar do status, e o `ls-files -v`; o código é 3. A proteção anterior continua.
- **Marca e arquivo ignorado juntos (sonda).** As duas linhas coladas mostram o ignorado e o marcado.
- **Spec antiga de mutante.** As duas âncoras mudadas acompanham o texto novo; as guardas e os testes são os mesmos.
- **Tamanho.** O item todo soma +6/-2 linhas de código, um comportamento.

## Provas
- `python3 -m unittest tests.test_fechar_sem_merge_marcado tests.test_fechar_limpar_clone.ComandoSugeridoSemMergeProtegido`: 9 testes, OK.
- Duas sondas no ambiente do teste, com o resultado descrito acima.
- Mutação: não repetida aqui; as duas specs do diff estão verdes no CI do commit revisado.
- Vermelhos no CI: só `catraca` e `catraca (conferência)`, com um motivo único, a troca do valor esperado tratada acima.

## Achados
- A2 (recomendado) bin/forge-fechar:958 · as duas chamadas de `status_sugerido` agora passam `--ignored`; o parâmetro opcional ficou sem uso. Sugestão: pôr a opção fixa na função e tirar o argumento, noutro item.

## Parecer
Aprovado. O A2 é simplificação e não segura o merge.

Pendência de texto, fora do código: o corpo do PR ainda descreve a primeira versão (com marca, só o `ls-files -v`; sem marca, igual a antes; três de quatro casos). Atualizar antes do merge.

No caminho com merge (`limpar_clones`), anterior ao PR e fora do delta, o clone com mudança visível e marca recebe só o status. Já está anotado no pedido como ideia.

- ci: 885df3ce69a42b0df6284059644f20a7d0bace75 verde
