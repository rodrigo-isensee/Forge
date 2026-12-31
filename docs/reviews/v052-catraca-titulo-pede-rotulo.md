---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-catraca-titulo-pede-rotulo
commit: 30d0623958d09d0efdbaa472958adfad6802577e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052 E900.1501 (PR 2055, título mudado depois do rótulo pede o rótulo de novo)

## Rodada anterior: reprovado no head `dcb9080b2ace53a881d308666cae137250bbbe2a`
Reprovado por um motivo só: o arquivo de teste novo reprovava um teste estrutural que já existia, e o CI daquele head estava vermelho por isso. A lógica da catraca estava correta e não precisava mudar. Os achados eram:

1. **A1, bloqueante,** `tests/test_catraca_titulo_pede_rotulo.py:37`: reproduzido. O git roda com `self.env` sem `sem_manutencao` no módulo e reprova `test_nenhum_modulo_roda_git_sem_o_ponto_unico` (`tests/test_ambiente_git.py:377`); parte 6/10 e `bateria` vermelhas no CI.
2. **A2, recomendado,** `tests/catraca.py:3076`: na espera, o caso comum, a mensagem diz só "tire e ponha de novo": não diz que é o dono quem faz nem que o título se acerta antes; o aviso da linha 3051 diz, mas só sai no vermelho.

### Conferência do pedido
- **Título trocado depois do rótulo, ou no mesmo segundo:** derruba o rótulo nos dois caminhos em que ele vale (posto depois do último push e conteúdo igual). Trocado antes, ou nunca: segue valendo.
- **PR sem necessidade de rótulo:** não muda; os eventos só são lidos quando há violação.
- **Promoção e PR já mesclado:** o caminho `liberado_por_pr_mesclado_ou_none` não recebeu a condição nova e segue como antes.
- **Eventos que não vêm ou passam de 3 páginas:** recusa em vermelho, com a causa na saída, como já era. O limite é de 300 eventos. Nos 500 eventos mais novos do repositório, a maioria dos PRs tem 4 ou 5 e o maior tem 9: PR normal fica longe do limite.

### O título corrigido depois do rótulo e os PRs abertos
- Dos 60 PRs mesclados atualizados por último, 40 tiveram o rótulo e nenhum teve troca de título depois do último: a regra não teria pedido nada a mais neles.
- Dos 6 PRs abertos naquela rodada, um é alcançado: o **2049**, com rótulo de 2026-12-31T15:32:34Z e título trocado às 17:24:33Z. A catraca dele estava verde. O workflow roda o script da base: depois deste merge, a próxima rodada da catraca nele (envio, edição ou rótulo) fica em espera, mesmo sem trazer a `develop`. Não fica sem saída: o dono tira e põe o rótulo uma vez, com o título já definitivo. O 2054, também rotulado, não teve troca de título.
- Devolver o título antigo não resolve, por desenho: o caminho é sempre o rótulo de novo.

### Provas daquela rodada
- CI concluído: vermelhas `suíte (python 3.12, parte 6/10)`, por teste reprovado e não por prazo, e `bateria`, o agregador. Verdes as outras nove partes, a mutação da spec deste item, a instalação e `catraca (conferência)`.
- Rodados: os 17 testes do módulo novo, OK; `LeituraEstatica`, reprovado (S1).
- Segurança: parecer próprio publicado no PR no mesmo head, também reprovado, pelo mesmo A1. Citado, sem refazer.

## Revalidação no head `30d0623958d09d0efdbaa472958adfad6802577e`
Delta lido: de `dcb9080b2ace53a881d308666cae137250bbbe2a` a `30d0623958d09d0efdbaa472958adfad6802577e`, pelo `forge-check parecer delta`: `tests/catraca.py` e `tests/test_catraca_titulo_pede_rotulo.py`, 6 linhas a mais e 4 a menos.

- **A1 fechado.** O módulo importa `sem_manutencao` e o usa na única chamada direta ao git. O teste estrutural que reprovava passa (S2), e a parte 6/10 está verde no CI.
- **A2 fechado.** A espera agora diz "acerte o título antes e peça ao dono que tire o rótulo e o ponha de novo": quem faz e em que ordem. O teste cobra a frase inteira, não mais só o fim dela.
- **Defeito novo:** nenhum. Em `tests/catraca.py` só mudou o texto da mensagem; a condição, o código de saída e a ordem das conferências são os mesmos. A outra espera, a do rótulo anterior ao último push, mantém o texto que o teste dela procura.

## Sondas
- S1 · rodada anterior: python3 -m unittest tests.test_ambiente_git.LeituraEstatica · espera: OK · obtido: FAILED (failures=1), linha 37, `self.env` não é montado com sem_manutencao
- S2 · head novo: python3 -m unittest tests.test_ambiente_git.LeituraEstatica tests.test_catraca_titulo_pede_rotulo · espera: OK · obtido: Ran 28 tests, OK

## Parecer
**Aprovado.** Os dois achados estão fechados e o conserto não trouxe defeito novo.

afrouxamento real: não. A condição nova só tira a liberação pelo rótulo do próprio PR; nenhum caminho passa a liberar, e o delta só muda texto de mensagem e teste. Com o título mudado e a lista de execuções fora do ar, o resultado passa de vermelho a espera, porque essa lista deixa de ser consultada; os dois barram o merge. O rótulo é pedido só porque `tests/catraca.py` é arquivo protegido.

- ci: 30d0623958d09d0efdbaa472958adfad6802577e verde

No CI do head, as dez partes da suíte, a mutação da spec deste item, a instalação e `catraca (conferência)` estão verdes; pendentes, só os que esperam parecer e rótulo.

O 2049 segue aberto, com o título trocado depois do rótulo: a fila já o põe antes deste PR.
