---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-remover-trava-pesado
commit: 0e8bf0b4f99b421cb1aef48968f6e75ac30363a5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 · PR 1040, REMOVER-TRAVA-PESADO opção 1b (1.ª rodada, E14.653)

Head revisado `0e8bf0b4f99b421cb1aef48968f6e75ac30363a5`, Base-sha `89c8f592104c5bec01390307e2f13b941bee862f`. Primeira rodada: não havia parecer anterior meu nesta branch, então li o PR inteiro contra a base (7 commits, de 4e17766b a 0e8bf0b4). Escopo conferido com a E14.588 e a pergunta ao dono de 29/11 16:22 (opção 1b: tirar só a recusa e manter a espera por fila, carga e memória).

## Ferramentas (citadas, sem refazer)
- ci: 0e8bf0b4f99b421cb1aef48968f6e75ac30363a5 verde
- `gh pr checks 1040`: suíte 1/5 a 5/5 (python 3.12), bateria (passos, verificações longas, python 3.14, pareceres, espera parecer), instalação, teto de pulados, árvore já provada, catraca (conferência) e catraca (espera rótulo) verdes; runs 46331442215 e 46331493842, os dois com headSha 0e8bf0b4 e conclusão success.
- Testes do arquivo mudado, pela ordem do dono de 29/11 20:51: `tests.test_pesado_v046`, `tests.test_pesado_fila`, `tests.test_hooks.PesadoEsperaESegue`, `tests.test_hooks_volta_propriedades.VigiaAgentesPesado` e o teste de custo `tests.test_afetados_catraca_custo`: 50 testes OK (1 pulado). `tests.test_maquina.FilaPesada`, `tests.test_sandbox_controle.ControleVazio` e `tests.test_agentes_clone.EstadoDoCloneInerte`: 23 OK.
- Mutantes em 0e8bf0b4: `bin/forge-mutante --processos 1 tests/mutantes/v048-remover-trava-pesado.json`: M1 (pesado.py:458), M2 (470) e M3 (478) morreram. `--conferir --base 89c8f592`: os trechos de cada spec estão no lugar.
- `bin/forge-mutante --cobertura --base 89c8f592` sai com rc=1 por uma linha: `apagada · hooks/pesado.py:88(base) · achada`, o ternário da função `aguardando_o_dono`, que saiu inteira. As duas isentas que ficaram casam (linhas 89 e 469 da base); as duas specs editadas (`v0442-pesado.json`, `v0480-vigia-agentes-pesado.json`) perdem só os mutantes do código apagado.
- `python3 tests/catraca.py --base 89c8f592` local: R-CONFORMIDADE (fixtures caem de 3711 para 3707; `test_aguardando_o_dono_so_na_secao` apagado) e R-QA (a mesma linha 88 apagada). As três cabem no rótulo `afrouxa-regra` que o título do PR já pede. A lista "valor esperado trocado" (FilaPesada, Fila, TravaDeVinteMinutos, ProcessoOrfao, ControleVazio) foi relida abaixo.

## Leitura
- `hooks/pesado.py` (19+, 43-): a recusa do cartão em "Aguardando o dono", o `registrar_a_recusa` e o vigia de prazo saem; a sessão que acabou só sai da fila (`return`, com o `finally` soltando a senha); vencido o teto, uma linha `R-TETO: aviso: ...` vai ao stderr e ao `systemMessage`, no formato do `agentes`. A vez de quem a tem não é tomada (o `gravar_a_vez` só roda no caminho admitido). `vivas`, `trava` e `agora` existem no aviso: o laço roda pelo menos uma vez (`range(int(espera_s()/PASSO_S)+1)`, com `espera_s()` limitado a 0 ou mais).
- Timeout: sem o vigia, o teto do pesado é a espera de 240 s, abaixo do `timeout` 300 do PreToolUse no `hooks.json`; o teste de prazo agora confere `ESPERA_S <= timeout - 2` e a ausência de `PRAZO_DO_HOOK_S`. Se o Claude Code matar o hook no limite, a ação segue, o que bate com "nunca recusa", e a senha do processo morto sai na poda da fila.
- Testes: os valores esperados trocados ainda separam "esperou" de "admitido" (`FilaPesada.vez_de`), sem afrouxar o que cada caso prova: o motivo, a posição na fila e a vez que fica com o primeiro estão nas asserções. `PesadoEsperaESegue` roda o hook de verdade, com o prazo de produção no caso do vigia; o teste da sessão que acabou confere que stderr e stdout ficam vazios. Teste de ausência relido: `assertFalse(hasattr(pesado, "PRAZO_DO_HOOK_S"))` mira o nome que o diff tirou.
- Docs: `docs/hooks.md` diz "nunca" na coluna de recusa e descreve a espera; `R-TETO` troca "nunca em paralelo" por "em fila", e o `verificada_por` passa a "espera do `pesado`"; o detalhe do teto fica no `docs/hooks.md` (commit 9939b94a, teto de texto). Changelog em fragmento.
- Teto H1: 62 linhas de código mudadas num só arquivo, a maior parte remoção; um comportamento.
- Commits: Conventional Commits em português, com a etapa; o título do PR traz `[afrouxa-regra: R-TETO, parte pesado, ...]`.

## Achados
- A1 (recomendado) tests/test_hooks.py:5173 · `PesadoEsperaESegue` fica depois do `if __name__ == "__main__": unittest.main()`; rodar o arquivo direto não executa a classe (o discover e o `-m unittest` executam). Mover a classe para antes do bloco.
- A2 (recomendado) tests/test_agentes_clone.py:214 · O nome `..._bloqueia` contradiz o caso (agora espera e segue); ficou assim para a catraca não acusar teste renomeado. Renomear num cartão depois do merge, junto do rótulo.

## Parecer
Aprovado. A opção 1b do dono está implementada sem sobra: o hook espera fila, carga e memória e, no teto, segue com o aviso, sem tomar a vez de ninguém; o vigia e a recusa do cartão saíram com os mutantes e as isentas acertados. Os mutantes novos morrem e o CI do head está verde. O merge depende do rótulo `afrouxa-regra` do dono na catraca: cobre as duas R-CONFORMIDADE e a R-QA da linha 88 da base. Essa última não tem isenta possível: a condição apagada (`achada`) tem 6 caracteres e a isenta pede trecho de 8 ou mais não brancos (sondei três trechos, todos `isenta velha`). Os achados são recomendados.
