---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-autores
commit: 0872fe0cadf4b5e64c4f32b8b42ecff45382ee50
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (E1.3229, PR 1645, P5a do COPIA-APAGA-AO-ENVIAR, M14)

Revalidação na volta E1.3236. Delta lido: `forge-check parecer delta docs/reviews/v049-copia-apaga-autores.md`, intervalo c4d94a052..0872fe0ca, no domínio só `tests/mutantes/v049-copia-apaga-autores.json` (+2 mutantes) e `tests/test_forge_copia_varrer.py` (+3 casos no teste de forma da classe `Autores`). Código de produção (`bin/forge-copia`) sem mudança no delta; o resto do parecer anterior (no c4d94a052) segue valendo.

## Achados
- A1 (recomendado) bin/forge-copia:1050 · o predicado de forma do autor repete o de autores_vigentes (hooks/agentes.py:868) com divergência pequena (bool em `desde` passa lá, não aqui); quando hooks/agentes.py for tocado, extrair um `forma_de_autor` único e deixar só a política (pula ou levanta) em cada lado

## Parecer
Aprovado. O delta responde aos achados A1 e A2 do QA: as duas guardas que já estavam em `bin/forge-copia:1052` (`desde` finito) e `bin/forge-copia:1053` (todo item de `escrita` é texto) ganharam caso de comportamento do ramo de falha e mutante declarado em `tests/mutantes/v049-copia-apaga-autores.json`, um por linha de guarda. Os casos novos matam as trocas: `desde` NaN ou -inf sem o `isfinite` deixa `agora - desde < prazo` falso e a cópia sairia; `escrita` `["melhoria/outra", 1]` sem a guarda por item valeria como registro de outra branch e a cópia sairia; o teste espera a cópia mantida nos três. Os textos `de` dos dois mutantes batem com a fonte (conferido por grep nas linhas 1052 e 1053). Comentários dos casos curtos e no ponto.

Commits do delta: dois, Conventional Commits em português (`test(copia)` e `test(mutante)`), só teste e spec; o item da volta tem commit.

Verificação: `python3 -m unittest tests.test_forge_copia_varrer.Autores` no 0872fe0ca: 8 testes, OK. O `bin/forge-mutante --processos 1` local com a spec foi recusado pelo semáforo da máquina (carga acima do teto) sem executar; cito o job do CI `mutação (specs do diff) (tests/mutantes/v049-copia-apaga-autores.json)` no run 50907351370, no 0872fe0ca: pass (todos os mutantes da spec mortos, os dois novos inclusos). Suíte, instalação e verificações longas no mesmo run, todos pass.

- ci: 0872fe0cadf4b5e64c4f32b8b42ecff45382ee50 verde
run 50907351370 (CI) no 0872fe0ca concluído em success, jobs fora bateria (pareceres), bateria e catraca todos verdes.
