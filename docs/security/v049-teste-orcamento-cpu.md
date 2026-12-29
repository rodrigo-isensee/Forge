---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-orcamento-cpu
commit: ee2a83f460afdb4b202655e00f69524c4c37c209
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049-teste-orcamento-cpu, revalidação (E1.4202, PR 1844)

Aprovado, sem achado novo. Delta lido com `forge-check parecer delta`, de 925188b96330252612c73387776e4df95ef1e92b ao `commit:`: só `tests/test_hooks_volta_propriedades.py` e o fragmento do changelog. Hooks, vigia de prazo e `timeout` de 10 s não mudam.

## Gatilhos
Gatilhos: teste de controle do Forge (hooks `conformidade` e `parecer`), classe C.

## Achados

## Sondas

## Detalhe dos achados
**A1 do parecer anterior: resolvido.** `TETO_DE_CPU_S` (`tests/test_hooks_volta_propriedades.py:47`) é o corte de 10 s menos 2, e `acima_do_orcamento` (linha 241) o confere junto do crescimento, sobre a menor CPU das tomadas. O passo linear que chegava a 10 s no maior texto agora reprova. `test_t_orcamento_reprova_o_custo_fixo_e_o_linear_acima_do_teto` prova com 9 s postos no `conformidade` real, fixos e proporcionais às palavras.

**Um custo entre 3 e 8 s, que agora passa no teste, leva ao corte de 10 s e libera a chamada?** Se o alarme interrompe o passo, não: o vigia recusa antes. Se não interrompe, sim, com a máquina carregada.

Sonda no `conformidade` real, com 20 mil palavras, o vigia de produção alongado pela carga e o corte de 10 s. A CPU é gasta de propósito em `excede_o_teto`, com e sem o alarme bloqueado. Carga de 24 a 39, limite de 4 núcleos; duas rodadas por linha:

| CPU posta | O alarme interrompe? | Corte | Resultado |
|---|---|---|---|
| nenhuma | sim e não | 10 s | recusa em 0,9 a 1,2 s |
| 4 s | sim | 10 s | recusa pelo vigia em 4,1 s |
| 7,5 s | sim | 10 s | recusa pelo vigia em 4,8 e 4,9 s |
| 1 s | não | 10 s | recusa em 4,0 e 4,8 s |
| 2,5 s | não | 10 s | uma recusa em 9,9 s; uma **liberada** no corte |
| 4, 6 e 7,5 s | não | 10 s | **liberada** no corte, nas seis rodadas |
| 4 s | não | sem corte | recusa, mas só em 14,2 e 15,5 s |
| 7,5 s | não | sem corte | recusa, mas só em 23,5 e 25,8 s |

- **O que explica:** o teste conta CPU, e o corte conta relógio. Com esta carga, 4 s de CPU viraram cerca de 15 s de relógio.
- **Por que não é achado:** a liberação exige um passo longo que o alarme não interrompe, e ele não existe hoje. O pior caso medido aqui foi de 1,59 s de CPU, e o vigia o cobre. Seria preciso antes uma mudança futura no hook.
- **O teto antigo também não fechava isso:** 2,5 s de CPU, que ele aprovava, já foram liberados numa das duas rodadas. Com a máquina livre, um passo abaixo de 8 s ainda cabe nos 10 s, com pouca folga (conta, não medida).
- **Onde não há `SIGALRM`** (`hooks/_comum.py:2886`) o vigia não existe, e qualquer passo lento se comporta como o que o alarme não interrompe. Já era assim antes deste PR.

O corpo do PR e a docstring declaram a faixa abaixo de 8 s que o teste não pega.

afrouxamento real: sim, estreito e só no teste. Ele deixa de reprovar o custo fixo e o linear de 3 a 8 s de CPU, que o teto antigo reprovava com a máquina livre, e nenhum outro teste cobre a faixa toda. Nenhum controle em produção fica mais fraco. De 8 s em diante, a perda da versão anterior foi fechada. Pelo `R-DECISAO`, o PR pede o rótulo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. `gh pr checks 1844` no `commit:`: verde nas dez partes da suíte, na mutação, na instalação, no teto de pulados e na catraca; pendente só `bateria (espera parecer)`.
- ci: ee2a83f460afdb4b202655e00f69524c4c37c209 verde

Rodados aqui os três testes de orçamento: OK em 362 s, com pior CPU de 1,59 s (limite de 8) e maior crescimento de 1,75 vez (limite de 3). Sem varredura de segredo nem de dependência: o delta não traz nenhum dos dois.

Limite da prova: a CPU foi posta só no `conformidade`, e o passo que o alarme não interrompe foi simulado pelo bloqueio do sinal.
