---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-espera-inteira
commit: 320bf7caf89be22c4510ce2eea25dfe5bfe0bb7d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-06
---
# Review: v049, SEMAFORO-ESPERA-NAO-INTEIRA-ORFAO (PR #1270, E1.746)

Li o diff `d7841adc..320bf7ca` (3 commits: teste, spec, trecho do dono) e a função `semaforo_pesado` inteira em `.githooks/pre-push`. O trecho no arquivo travado foi aplicado pelo Controlador e vale como do dono pela DECISÃO DO DONO de 2026-12-06 07:44 no pedido v049, que cita o commit `320bf7ca` (PR 1270).

- ci: 320bf7caf89be22c4510ce2eea25dfe5bfe0bb7d verde

`gh pr checks 1270`: o run 47590495081, com `headSha` 320bf7ca e conclusão `success`, passou as 10 partes da suíte, `instalação (python 3.14)`, `bateria (verificações longas)`, `teto de pulados` e `catraca (conferência)`. O rc 8 vem só de `bateria (espera parecer)`, pendente até este parecer. Os `skipping` são os jobs de push na develop.

## O que foi conferido
1. **Faz o que o pedido pede.** Fecha o A3 de `docs/reviews/v048-semaforo-pre-push.md` e de `docs/security/v048-semaforo-pre-push.md`. O valor de `FORGE_SEMAFORO_ESPERA_S` é validado como `^[1-9][0-9]{0,5}$` antes de lançar o semáforo em segundo plano. Fora do formato, o hook avisa e usa 300. A conta `$((SECONDS + teto))` não recebe mais texto que o bash avaliaria como expressão: os casos `a[$(...)]` e crase deixam de executar comando, 1.5 e espaço deixam de abortar a função com o semáforo órfão, e 20 dígitos deixam de virar teto sem fim. Vazio continua 300 pelo `${...:-300}`, sem aviso. No sandbox, a função sai antes da guarda, e o valor não chega a ser usado.
2. **Tamanho (H1).** 6 linhas de código em `.githooks/pre-push` (o `if`, o aviso, a atribuição e 2 de comentário). Um comportamento só.
3. **Testes de comportamento.** `tests/test_pre_push_semaforo.py` ganha 8 testes que rodam o hook de verdade num repositório descartável, com um semáforo falso que dorme 3 s. Cada teste confere o rc 0, o semáforo morto depois do envio, o aviso uma vez só, a ausência de erro de conta e a ordem "antes" (o envio esperou a vez). Os casos de ataque conferem que o arquivo `invadiu` não existe. O inteiro válido (1) prova o teto vencido sem aviso. O ambiente vem do `AMBIENTE` limpo do módulo irmão. Suíte do item rodada à mão: `python3 -m unittest tests.test_pre_push_semaforo`, 17 testes OK em 48,6 s.
4. **Guardas e mutantes.** Uma linha de guarda mudada (`.githooks/pre-push:655`), com 3 mutantes (M1 desliga a guarda, M2 aceita 31 dígitos, M3 aceita zero à esquerda). `bin/forge-mutante --processos 1 tests/mutantes/v049-semaforo-espera-inteira.json`: M1, M2 e M3 morreram; M3 morreu por erro do teste declarado (o `rodou-ordem` não existe quando o hook aborta), o que conta como morte. `--conferir --base d7841adc`: "o trecho de cada spec do diff está no lugar". `--cobertura --base d7841adc`: só `não coberto: .githooks/pre-push`, porque a ferramenta não analisa shell. Conferi o shell à mão: a única condição nova é a linha 655, coberta pelos 3 mutantes.
5. **Regras.** R-VERIFY: nenhum `--no-verify` nem `--force`. R-CUSTO: nada pago. R-NEUTRO: nada de projeto. O fragmento `changelog.d/v049-semaforo-espera-inteira.md` está presente, e o comentário de cabeçalho da função (padrão 300 s) continua certo.
6. **Commits e Entregar.** Conventional Commits em português, um por mudança coerente. Os itens do E1.645 (teste vermelho, spec M1 a M3, trecho do dono) estão nos três commits.

## Parecer
**Aprovado** no head `320bf7caf89be22c4510ce2eea25dfe5bfe0bb7d`. A guarda é mínima, fica no lugar certo (antes do `&`, que é onde o órfão nascia) e tem teste de comportamento para cada ramo. Os 3 mutantes declarados morreram, e o CI do head está verde. Não há achados.
