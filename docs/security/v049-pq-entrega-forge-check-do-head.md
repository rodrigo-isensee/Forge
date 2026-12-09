---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pq-entrega-forge-check-do-head
commit: 5d1f0429eb767c5a0073c983fa0dcdc128fe9561
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 (PQ-ENTREGA-COM-FORGE-CHECK-VIGENTE; E1.1191, PR 1364)

- ci: 5d1f0429eb767c5a0073c983fa0dcdc128fe9561 verde

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`, texto do PQ do autor no `brief gerar` de código e no `--volta`), classe C.

## Escopo lido
Diff `c6f8567d..5d1f0429`: `bin/forge-check` (`MUDA_O_FORGE_CHECK` em `bin/forge-check:11169`, `forge_check_da_entrega` em `bin/forge-check:11172`, chamadas em `bin/forge-check:5716` e `bin/forge-check:11464`), `bin/forge-testes`, `tests/test_pq_entrega_do_head.py`, `tests/apoio_volta_unica.py`, `tests/provas/v0479-corpus-custo.md`, `tests/mutantes/v049-pq-entrega-do-head.json` e `changelog.d/v049-pq-entrega-forge-check-do-head.md`; o corpo do PR 1364; e, fora do diff, o consumidor do PQ (`conferir_provas`, `bin/forge-check:12137`), a lista do `scripts/reexecutar-provas.py:45` e a lista de papéis só de leitura em `hooks/conformidade.json`.

## Verificações
- **Autoaprovação (pergunta do brief): não há caminho.** A troca só muda o texto que o autor roda na própria cópia, onde ele já executa o código que escreve; nenhum portão passa a confiar no resultado. Na conferência, a linha `bin/forge-check entrega ...` não casa a isenção `forge-check entrega` (`bin/forge-check:12155`, "é esta conferência") e cai no `comando_permitido` (`scripts/reexecutar-provas.py:45`), que só aceita unittest e git de leitura: sai "não reexecutada (comando fora da lista permitida); fica com o relatório do autor e o CI", sem aprovar e sem rodar código da branch na sessão de quem confere (sonda local com o `conferir_provas` real; o teste 4 de `tests/test_pq_entrega_do_head.py` prova o mesmo com o `rodar_prova` armado para falhar). A conferência da entrega, o `forge-check pr` dos revisores e os pareceres seguem com o `forge-check` vigente; o papel conferente, só de leitura, nem pode chamar programa com caminho (`hooks/conformidade.json`, `so_leitura`). Um autor que adultere o `bin/forge-check` da cópia para dar rc=0 só falsifica o próprio relatório, que já não era prova (G3-ENTREGA-PELO-CI: a prova é o CI do head).
- **Sem injeção no comando.** `forge_check_da_entrega` devolve uma de duas constantes; o texto do Entregar só decide qual, nunca é interpolado. O resto da linha segue sob `interpolacao_segura` (inalterado). A correção do `--base-sha`/`--desde` no selo (`bin/forge-check:11717`) casa também a forma com `bin/` e só troca os dois valores.
- **Casamento.** Regex linear (sem aninhamento de quantificadores), sem custo com entrada longa (sonda com 200 mil caracteres). Parecidos ficam no vigente (`stacks/x/bin/forge-check`, `bin/forge-checklist`, `bin/forge-x`; teste 3 e mutante M2); `bin/forge_x.py.bak` casa, falso positivo inofensivo (só faz o autor rodar a cópia). Fora do Forge (`e_o_forge`, que recusa projeto com `.forge/versao`) segue o vigente (testes 3 e 7, mutante M1).
- **Teste e CI.** Rodei `python3 -m unittest tests.test_pq_entrega_do_head` na cópia do head: 8 testes, OK. `gh pr checks 1364` no head `5d1f0429`: suíte 1/10 a 10/10, bateria (passos, verificações longas, python 3.14, pareceres), instalação, teto de pulados, árvore já provada e catraca (conferência) verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, e `catraca` vermelha pelo rótulo `afrouxa-regra` do dono (fora da linha do CI pelo brief).
- **Custo dos hooks.** +553 passos (+0,325% acumulado sobre a base, na alçada de +0,5%), com prova em `tests/provas/v0479-corpus-custo.md`.
- **PA-7.** AR-10 conferido (o texto que saiu da isenção não é executado por outro caminho); AR-5, AR-7, AR-8, AR-11, AR-13 a AR-15: o diff não toca interpretador em caminho que decide, pasta do git, `cd`, `gh api` nem guarda de hook; AR-12: mutantes M1 a M4 batem com as linhas do head.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática, o teste novo e sondas locais do `conferir_provas` e da regex; varreduras de segredo e de dependências não se aplicam (o diff não traz segredo, dependência nem workflow).
