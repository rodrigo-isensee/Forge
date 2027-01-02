---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-sinal-int-develop
commit: 7698410456a3d9c7a887cc8f17636bc5ae008ff2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2027-01-02
---
# QA: v052, teste do Ctrl+C no `jarvis-forge` (E900.1780, PR 2096)

Diff de `c5ed6a38` a `76984104`: `tests/test_jarvis_forge_sinal.py` e um fragmento de changelog. Nenhum arquivo de produção mudou.

afrouxamento real: não. O teste do Ctrl+C mantém as mesmas asserções (o `claude` recebe o INT, o atalho segue esperando, código 7, limpeza, sem sobra) e só fixa o instante do sinal na entrada da espera. Ele continua caindo com o atalho que deixa de esperar. O teste de HUP e TERM, cujo laço foi refeito, cai na base e no head com o mesmo atalho alterado, nas mesmas chamadas (7 e 10).

- ci: 7698410456a3d9c7a887cc8f17636bc5ae008ff2 verde

## Achados
- A1 (recomendado) tests/test_jarvis_forge_sinal.py:232 · se a espera não chega, o teste cai em 20 s, mas a mensagem não diz isso: `ProcessLookupError` do ptrace (laço com chamadas) ou "acabou antes (estado 9)" (bloqueio). O prazo deve virar falha que o nomeie.
- A2 (recomendado) scripts/jarvis-forge:506 · anterior a este diff: INT no grupo entre a criação do `claude` e a espera encerra o atalho com -2 (reproduzido, instante forçado), sem esperar a sessão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Módulo não cai com a máquina carregada | módulo inteiro, 5 rodadas | CPU saturada | passou: 9 de 9 nas 5 |
| Na base, o instante forçado derruba com -2 | método da base sem edição, atalho segurado após criar o processo, 3 vezes | sinal antes da espera | reproduzido: `-2 is not None` nas 3 |
| O teste cai se o atalho deixar de esperar no Ctrl+C | atalho alterado só em cópia do QA | espera pelo `claude` | caiu: `-2 is not None`; com trap que sai, `130 is not None` |
| Espera que nunca chega: erro em até 20 s, sem prender | atalho em laço (3 vezes) e bloqueado em leitura (1) | prazo | caiu em 20,0 s a 20,1 s, sem prender; texto do erro pouco claro (A1) |
| HUP e TERM na criação seguem protegidos | método da criação, atalho que espera após HUP e TERM | laço refeito | caiu na base e no head |

O critério do erro em até 20 s foi atendido no prazo e no veredito, e só em parte na clareza. Não bloqueia: o teste reprova e não prende a suíte em nenhuma das formas testadas, e o prazo com essa mensagem já existia no laço da base.

## Sondas
- S1 · base, INT com o atalho segurado na chamada seguinte à criação · espera: queda do teste com -2 · obtido: `-2 is not None`, 3 de 3
- S2 · atalho com `claude` em segundo plano e `wait` · espera: teste cai · obtido: `-2 is not None`
- S3 · o mesmo, com trap de INT que sai · espera: teste cai · obtido: `130 is not None`
- S4 · atalho sem `wait`, em laço · espera: erro claro em até 20 s · obtido: `ProcessLookupError` aos 20,0 s
- S5 · atalho sem `wait`, bloqueado em `read` · espera: erro claro em até 20 s · obtido: "acabou antes da chamada esperada (estado 9)" aos 20,1 s
- S6 · atalho sem `wait`, com `exit 0` · espera: teste cai · obtido: `-2 is not None`

## Execução
Comando das 5 rodadas: `python3 -B -m unittest tests.test_jarvis_forge_sinal`, no head, com 4 laços de CPU do QA.

| Rodada | Testes | Tempo | Resultado |
|---|---|---|---|
| 1 | 9 | 77,6 s | OK |
| 2 | 9 | 85,4 s | OK |
| 3 | 9 | 74,9 s | OK |
| 4 | 9 | 67,4 s | OK |
| 5 | 9 | 76,9 s | OK |

Janela de carga (cgroup, `cpu.stat`; cota de 4 CPUs), das 00:16:29 às 00:22:53:

- início: usage_usec 61959449677, nr_throttled 150692, throttled_usec 57955550133
- fim: usage_usec 63494548570, nr_throttled 154529, throttled_usec 60834897846

A cota ficou esgotada em quase todos os períodos da janela, com a carga do QA somada à que já havia na máquina.

Vermelho antes do verde: a falha original depende de corrida, e a prova é o instante forçado na base (S1). Mutantes declarados: nenhum, o diff não muda linha de guarda. O head testado segue o do PR. Suíte inteira e mutação: não rodadas aqui, valem os checks do CI no head.
