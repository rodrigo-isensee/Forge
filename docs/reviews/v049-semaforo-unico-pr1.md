---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-unico-pr1
commit: 6c7ff2d1b9d2fa519711e58660de35e159d31715
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (semáforo único, PR-1, E1.3015)

Escopo: PR 1608, 1.ª rodada, diff 5c7addc9..6c7ff2d1 (5 commits, 17 arquivos). Referência: seções 2 (Interface) e 3 (PR-1) de `docs/kanban/desenho-semaforo-unico.md`.

- ci: 6c7ff2d1b9d2fa519711e58660de35e159d31715 verde
- run 50586358981 (pull_request, head 6c7ff2d1): suíte 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, árvore provada, catraca (conferência) e a mutação das 5 specs do diff, todos `pass`. Só `bateria (suíte verde, falta parecer)` estava pendente, à espera dos pareceres.
- à mão: `python3 -m unittest tests.test_forge_semaforo tests.test_semaforo_carga` no 6c7ff2d1 deu OK (11 testes, 12,7 s), dentro do sandbox do Bash. C1 e C2 rodaram de verdade, sem pulo.
- ferramenta: `bin/forge-mutante --cobertura --base 5c7addc9` deu rc 0. As guardas novas estão cobertas: `bin/forge-mutante:1855`, `bin/forge_semaforo.py:34` (com 4 mutantes) e `bin/forge_semaforo.py:42`. A da linha 34 da base aparece como `movida`, e a do rc da base, como `isenta`. `--conferir --base 5c7addc9` diz que o trecho de cada spec do diff está no lugar (AR-12).
- mutantes à mão: não rodaram. O semáforo local saiu 3 (sandbox) e a carga estava acima do teto, então a rodada foi recusada. Vale a prova do CI (job `mutação (specs do diff)`, uma linha por spec, todas `pass`).

afrouxamento real: não. Nenhuma guarda sai. As 8 entradas reapontadas (em `tests/mutantes/v048-semaforo-agentes.json`, `v049-mutante-teto-sem-vez.json`, `v049-mutante-vez-na-pasta.json` e `v049-mutante-vez-na-pasta-da-rodada.json`) mantêm o número de entradas e o texto de `guarda`, como o desenho pede. A isenta de `r.returncode == 0` em `bin/forge-mutante` é a mesma guarda, que foi para `bin/forge_semaforo.py:42` como `== SAIDA_VEZ`. A `--cobertura` a vê ali, coberta pelo primeiro mutante de `v049-mutante-teto-sem-vez.json` (o rc diferente de `SAIDA_VEZ` mede a máquina), que o CI matou. A spec nova `tests/mutantes/v049-semaforo-unico-pr1.json` ainda acrescenta 5 mutantes, um para cada operando da dispensa, para o `ValueError` e para a política no chamador.

tamanho: cerca de 60 linhas de código. São 42 do módulo novo, o saldo negativo do `forge-mutante` e 3 linhas do `MAPA`, bem abaixo do teto de 150 (H1). Há um comportamento só: nenhum.

## Parecer
Aprovado. O que conferi:
- Sem comportamento novo. `pedir_a_vez` (`bin/forge-mutante:1849`) dá as mesmas mensagens de antes: `o semáforo da máquina saiu <rc>` e `o semáforo da máquina passou do prazo ou falhou`. `"pega"` e `"dispensada"` seguem como `None`. Os ramos `push`, symlink e hook ausente, o `-s -E`, o `cwd=pasta`, o stdin e o stdout em `DEVNULL` e o timeout de `FORGE_SEMAFORO_ESPERA_S` saíram sem mudança para `bin/forge_semaforo.py:34-42`. Os testes existentes mudaram só nas listas de cópia; nenhuma asserção mudou, que era o oráculo do PR-1 no desenho.
- Interface conforme o desenho. São `esperar_a_vez(plugin, pasta)`, `Vez(estado, causa)` e os inteiros 0, 3 e 4. A causa do prazo manteve o texto de hoje, "passou do prazo ou falhou", e não o "passou do teto" do desenho, que era erro de digitação dele. Os testes existentes dependem desse texto.
- AR-2 e AR-4. `tests/test_forge_semaforo.py` tem um teste de comportamento para cada ramo: os 4 de `sem_vez` (rc, prazo, `OSError`, env inválido) e os 3 de `dispensada` (push, ausente, link). O teste também confere o hook do plugin e o cwd na pasta. Os dois módulos novos montam o ambiente do zero (`clear=True`, `sem_git_herdado`). AR-5: o `-s -E` em vez de `-I` está justificado na docstring do módulo.
- Dois desvios do desenho, os dois aceitos. (1) `bin/forge-testes:258` ganhou uma entrada no `MAPA`, apesar de o desenho dizer que nenhum PR toca o arquivo. A convenção `MODULO_DO_BIN` levaria só ao `test_forge_semaforo`, e os módulos que copiam o arquivo ficariam fora. A entrada tem teste em `tests/test_testes_tocados.py:109`. (2) `tests/test_semaforo_carga.py` não pula no sandbox e trata o `SAIDA_SANDBOX` como defeito. É mais forte que o pulo previsto, e a prova à mão acima mostra que passa dentro do sandbox.
- Commits em Conventional Commits, em português, um assunto cada. O fragmento `changelog.d/v049-semaforo-unico-pr1.md` e a linha de `docs/indice-forge.md` estão presentes.
- Em `tests/mutantes/v049-mutante-vez-na-pasta.json`, os dois mutantes da medida pelo plugin (rc e prazo) mutam agora a mesma linha, `bin/forge-mutante:1857`, porque os dois ramos passam por ela. Cada um é matado pelo teste do seu ramo, então a cobertura não cai.
