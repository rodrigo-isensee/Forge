---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vermelho-por-classe
commit: df7800f0b4d4bf69638cf61e9fbe76d0dfa3f0fd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-30
---
# Review: v048 (E14.750, PR 1061, 1ª rodada, c7616aea..df7800f0)

## Achados
- A1 (recomendado) skills/qa-testing/comandos.md:30 · a forma pronta do vermelho cita só `--modulos test_x`; falta a linha `--modulos test_x.Classe` para módulo grande que estoura o prazo, que é o motivo do item. Uma frase, num cartão.

## Verificação
- ci: df7800f0b4d4bf69638cf61e9fbe76d0dfa3f0fd verde (run CI do commit success: suíte 5/5, baterias e instalação)
- Escopo: 3 commits (34c38b85 feat, 8b477b20 e df7800f0 test), Conventional Commits em português; o diff contra o Base-sha toca bin/forge-testes, o teste, três specs de mutantes e o fragmento do changelog. Depois do head revisado, só 5649e43e (parecer de segurança) e a3b850bd (parecer de QA).
- Local: `python3 -m unittest -k vermelho_por_classe -k modulos_do_diff_primeiro -k modulo_de_pacote tests.test_testes_tocados`: 10 testes OK.
- Mutantes (1 processo, uma chamada por spec): v048-vermelho-por-classe M1 (l. 149), M2 (l. 1018), M3 (l. 1071), M4 (l. 1064), M5 (l. 1067) morreram; v0478-selecao-testes M6 (l. 1048) e vermelho-tests-evals M1 (l. 149), specs alinhadas ao texto novo, morreram. `--cobertura --base c7616aea`: rc 0, toda guarda mudada coberta.
- Ponto do brief, catraca: sonda direta no `unittest.defaultTestLoader.loadTestsFromName` com módulo que não importa: `tests.test_x` e `tests.test_x.T` gravam o mesmo id (`_FailedTest.test_x`), e `tests.evals.test_y` e `tests.evals.test_y.T` também (`test_y`). A falha de carga da base chega a `da_base` pela mesma chave com ou sem a classe, então o teste que já existia segue `não prova (herdada da base)` e nada vira prova nova. `existiam` e `modificados` são lidos pelo arquivo (`CLASSE_NO_FIM.sub`), com M4 e M5 provando o ramo.
- Classe inexistente (`test_lib.Inexistente`) sai rc diferente de 0 (o teste afirma); módulo sem arquivo com classe (`test_semmodulo.T`) sai 2 com a mensagem. A regex só aceita classe começando por maiúscula no fim, então `test_x.test_y` (um método) continua recusado.
- Tamanho (H1): cerca de 9 linhas de código em bin/forge-testes, dentro do teto; um comportamento só.

## Parecer
Aprovado. A classe no fim de `--modulos` só estreita o que roda (`tests.<modulo>` vai inteiro ao `loadTestsFromName`); a classificação continua usando o arquivo do módulo para a leitura da base (`existiam`), para o "módulo do diff" (`modificados`) e para a ordem dos módulos, e a entrada herdada da base tem a mesma chave que tinha sem a classe. Não há afrouxamento da catraca: o restringir por `--modulos` já existia e segue impresso como "(restrito por --modulos)"; a suíte inteira continua no CI do PR. A1 é de texto, vira cartão.
