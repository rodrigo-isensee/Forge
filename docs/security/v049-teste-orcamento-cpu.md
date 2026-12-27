---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-orcamento-cpu
commit: 925188b96330252612c73387776e4df95ef1e92b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049-teste-orcamento-cpu (E1.4159, PR 1844)

O diff só muda teste e fragmento de changelog. Os hooks, o vigia de prazo e o `timeout` de 10 s ficam iguais. O teste novo não depende da velocidade da máquina e pega o custo quadrático, mas perde uma faixa estreita do custo linear, que o teto em segundos pegava (A1).

## Gatilhos
Gatilhos: teste de controle do Forge (hooks `conformidade` e `parecer`), classe C.

## Achados
- A1 (recomendado) tests/test_hooks_volta_propriedades.py:185 · sem teto absoluto, um passo linear que o alarme não interrompe passa de 10 s no maior texto e o corte libera a chamada, com este teste e o OT1 verdes; somar `assertLess(cpu, PRAZO_DO_CLAUDE_CODE_S)`, folga de 2,3x sobre os 4,38 s do CI

## Sondas

## Detalhe dos achados
**Uma mudança que leve a decisão a passar de 10 s chegaria à develop sem outro teste reprovar?** No caso geral, não. Numa faixa estreita, sim.

Sonda local no `conformidade` real, com o vigia de produção e o corte de 10 s (`como_o_claude_code`). O passo lento é simulado por espera, com ou sem o alarme bloqueado, sem tocar os hooks:

| Mudança simulada | Entrada | Resultado | Quem pega |
|---|---|---|---|
| nenhuma | maior texto (149.824 caracteres) | recusa em 2,0 s | - |
| custo fixo que o alarme interrompe | OT1 (100.024 caracteres) | recusa em 3,4 s, pelo vigia | falha fechada |
| o mesmo | push legítimo e curto | recusa em 3,1 s | `test_t_vigia_de_prazo_recusa_com_marcador_e_libera_sem`, que espera 0 |
| custo fixo que o alarme não interrompe | OT1 | corte aos 10 s, liberada | OT1 no `test_corpus_nos_dois_hooks`, que espera 2 |
| custo linear que o alarme não interrompe | OT1 | recusa em 8,7 s | ninguém: o OT1 fica verde |
| o mesmo | maior texto | corte aos 10 s, **liberada** | ninguém: o crescimento é de no máximo 2 vezes, abaixo de 3 |

- **O que segura o caso geral:** o vigia (`hooks/_comum.py:2971`) recusa no prazo. OT1 e OT2 (`tests/fixtures/heredoc-volta-unica.json:253-254`) rodam com o corte real de 10 s (`tests/apoio_volta_unica.py:500`). Os passos do interpretador no corpus têm ruído zero.
- **O que escapa (A1):** o passo numa única chamada nativa, que não deixa o alarme agir, com custo linear entre 10 s no maior texto e 10 s no OT1 (1,5 vez de diferença de tamanho). Escapa também o custo próprio de um tipo de palavra que o OT1 e o OT2 não têm. Onde não há `SIGALRM` o vigia não existe (`hooks/_comum.py:2886`), e ali a faixa vale para qualquer passo linear que o corpus não conte. O teto anterior, de 3 s de CPU, reprovaria todos.
- **Caminho de ataque:** exige antes uma mudança futura no hook com esse custo; depois, um agente enche a chamada até perto de 150 mil caracteres, e a ação crítica passa. Hoje não há esse passo: o pior caso medido foi de 1,65 s de CPU. Por isso é recomendação, e não bloqueante. Severidade baixa, esforço P, dono: tech-lead (autor).
- **Correção mínima:** manter o crescimento e somar o teto absoluto de `PRAZO_DO_CLAUDE_CODE_S` (já importado no arquivo) à CPU da chamada. A máquina lenta que motivou o PR deu 4,38 s e não o derruba.

Limite da prova: as liberações foram medidas na sonda; que nenhum outro teste reprova na faixa do A1 vem da leitura dos testes de prazo, e não da suíte rodada com a mudança.

afrouxamento real: sim, estreito e só no teste. Nenhum controle em produção fica mais fraco, mas a guarda que impedia uma regressão linear de chegar à develop perde a faixa do A1. Com a correção do A1, a faixa acima de 10 s volta a reprovar e a resposta passa a não.

## Riscos aceitos e ferramentas
Nenhum risco aceito. No head, `gh pr checks 1844` deu verde nas dez partes da suíte, na mutação, na instalação, no teto de pulados e na catraca; pendente só `bateria (espera parecer)`.
- ci: 925188b96330252612c73387776e4df95ef1e92b verde

Rodados aqui, com a máquina carregada: `test_t_orcamento_por_numero_de_palavras` (maior crescimento de 1,74 vez, para o limite de 3) e `test_t_orcamento_reprova_o_custo_quadratico`, os dois OK em 227 s. Sem varredura de segredo nem de dependência: o diff não traz nenhum dos dois.
