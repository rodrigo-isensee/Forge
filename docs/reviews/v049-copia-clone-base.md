---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-clone-base
commit: 96ef72ad89a9c23339992f8189293161f931123c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049, o clone usa a base de objetos conferida (PR #1488, corte C2 do COPIA-LEVE-DISCO, revalidação da volta 2)

O autor é outra instância do `tech-lead`, e este review é um portão independente. Esta é a revalidação E1.2212, sobre o head `96ef72ad`, e lê só o delta `6db05c5a..96ef72ad`. A rodada anterior (E1.2195, head `6db05c5a`) aprovou com dois recomendados (A3 e A4). A volta 2 corrige o A3 da segurança: dentro do sandbox, a base que o próprio processo pode escrever deixa de valer.

- ci: 96ef72ad89a9c23339992f8189293161f931123c verde

(`gh pr checks 1488`, run 49400619071 no head. Na 1.ª tentativa, a `suíte (python 3.12, parte 6/10)` falhou em `tests/test_semaforo_rodada.py:204`, no `test_rodada_sob_a_vez_da_sessao_que_a_lancou_nao_espera`. A asserção é de controle: de outra sessão, a espera deve passar de 3 s, e o obtido foi 0.0003 s. A suíte classificou a falha como `tipo=teste-de-tempo`. **É instabilidade, não defeito do diff.** O teste e o `hooks/pesado.py` que ele exercita não mudaram no delta, e nenhum dos dois importa o `bin/forge-copia`. O teste passou no CI do head anterior, com o mesmo código, e passou 3 vezes seguidas aqui em ambiente limpo. Nas 25 últimas rodadas falhas do repositório, essa falha só aparece neste run. Na 2.ª tentativa do run, o job da parte 6/10 (152061350095) saiu `success`. Com isso, os 28 checks do head ficam em `pass`, entre eles as 10 partes, instalação, bateria (passos, python 3.14, verificações longas, pareceres), as specs de mutação do diff (`v049-copia-leve-7.json` incluída), catraca e catraca (conferência); os demais estão em `skipping`, por desenho.)

## Delta lido
`forge-check parecer delta docs/reviews/v049-copia-clone-base.md` deu `revalida: sim` (o `bin/forge-copia` mudou depois do parecer). No domínio do review estão `bin/forge-copia`, `tests/mutantes/v049-copia-leve-7.json` e `tests/test_forge_copia_base.py`. Li o commit de código `96ef72ad` e passei pelos 3 de pareceres (`2776b1c4`, `8ebfdc64`, `53b8ad27`). O diff de código soma 5 linhas em `bin/forge-copia`: a guarda e a docstring.

## O que foi conferido
1. **A guarda (`bin/forge-copia:859`).** Com `SANDBOX_RUNTIME` no ambiente, `base_conferida` recusa a base se o processo escreve (`os.access(..., W_OK)`) na pasta de estado (caminho real), em `objetos/` ou na base. Essa recusa vale para qualquer pasta corrente, e por isso cobre os dois casos em que o `cruza_o_sandbox` não vê o `settings.local.json` do principal: o clone rodado de fora de repositório e o rodado da cópia do agente. `SANDBOX_RUNTIME` já é o marcador do sandbox na escrita da base (`:816`), então não entra mecanismo novo. Fora do sandbox, nada muda. Conferi a premissa no sandbox real desta sessão: `~/.local/state/forge` existe e `os.access` dá falso para escrita, então a base continua valendo nas sessões comuns.
2. **Testes.** O teste do ramo de falha cobre S3 (de fora do repositório) e S4 (da cópia do agente) com a base adulterada, e o clone sai sem `--reference` e sem alternates. O teste do ramo de sucesso, dentro do sandbox com a base somente leitura, prova que ela vale e que não há aviso. O `os.access` é trocado só para os 3 caminhos da base, e o resto fica real. Rodei `python3 -E -s -m unittest tests.test_forge_copia_base tests.test_forge_copia_gc` em ambiente limpo (`env -i`): 44 testes, OK.
3. **Mutantes.** `forge-mutante --cobertura --base 6db05c5a` dá `coberta · bin/forge-copia:859`, com dois mutantes declarados em `tests/mutantes/v049-copia-leve-7.json`. Um tira a condição de escrita (toda base deixa de valer no sandbox), e o teste do ramo de sucesso o mata. O outro tira a condição do sandbox (a base gravável deixa de valer fora dele), e o teste do clone comum o mata. Rodar os dois aqui foi recusado pelo semáforo da máquina (load1/nproc 1.00, com teto de 0.75, nada executado). Cito o job `mutação (specs do diff) (tests/mutantes/v049-copia-leve-7.json)`, verde no head, sem refazê-lo.
4. **Escopo e commits (H1).** O delta corrige só o A3 da segurança, com uma guarda e um comportamento. A mensagem segue Conventional Commits em português. Cito o parecer da segurança (`R-SEGURANCA`) sem refazê-lo.

## Achados
- A3 (recomendado) bin/forge-copia:928 · Sem mudança na volta: depois do C2, o --desligar quebra as cópias que usam a base (fatal: bad object HEAD) até o --atualizar. O help não avisa, e o critério de reversão não diz como dissociar (repack -a -d e apagar o alternates).
- A4 (recomendado) bin/forge-copia:670 · Sem mudança na volta: a sombra confere o sandbox em dirname(comum), que só é o topo quando o .git fica dentro do repositório (falha com --separate-git-dir ou GIT_DIR externo). Passar o topo de quem chama (:557) iguala a conta à do C1.
- A5 (recomendado) bin/forge-copia:859 · A guarda testa a escrita só em estado, objetos/ e na base, não nas pastas de dentro dela (objects/, refs/). Um allowWrite mais fundo, na base/objects, passaria. Incluir base/objects e base/refs na tupla custa pouco e fecha o caso.

## Sondas

## Parecer
**Aprovado.** A volta 2 fecha o A3 da segurança com uma guarda só, com o marcador de sandbox que já existe. Os dois ramos têm teste de comportamento e mutante declarado, verdes no CI do head. A falha da parte 6/10 na 1.ª tentativa é instabilidade de um teste de tempo fora do diff, e a 2.ª tentativa a deixou verde. O A3 e o A4 deste review seguem recomendados e viram cartão depois do merge. O A5 é novo, apareceu só pela leitura do delta, e também é recomendado: o caminho real, com a pasta de estado inteira montada somente leitura, está certo e testado.
