---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-orcamento-cpu
commit: 925188b96330252612c73387776e4df95ef1e92b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, orçamento de CPU pelo crescimento (E1.4158, PR 1844)

Lido o diff inteiro contra a base (`tests/test_hooks_volta_propriedades.py` e o fragmento do changelog). Revisor sem autoria no código.

## Achados
- A1 (recomendado) tests/test_hooks_volta_propriedades.py:185 · sem teto absoluto, a decisão de 12 s de CPU (linear ou fixa) passa, reproduzido nos dois hooks; somar ao crescimento um teto folgado abaixo de 10 s, por exemplo 8 s, sobre a menor CPU das tomadas
- A2 (recomendado) tests/test_hooks_volta_propriedades.py:156 · a docstring diz que o corpus conta o custo que não depende das palavras, mas não diz que o custo linear por palavra também sai deste teste, nem que o trabalho dentro de uma chamada nativa fica fora do corpus; o corpo do PR diz

## Sondas

## Parecer
Aprovado. O teste faz o que o item pede: a máquina lenta encarece os dois lados da comparação, e o custo quadrático reprova. O que ele perde está medido abaixo, é real e não muda nada na produção de hoje.

Sonda local: custo de CPU posto no `excede_o_teto` dos hooks reais, com o vigia largo dos testes, palavras `x`. "Teto de 3 s" é o anterior, sem o alongamento pela carga.

| Hook | Custo posto | CPU da chamada e da menor | Razão | Crescimento (novo) | Teto de 3 s | Teto de 8 s |
|---|---|---|---|---|---|---|
| conformidade | nenhum | 0,26 s e 0,21 s | 1,24 | passa | passa | passa |
| conformidade | linear, 12 s | 12,27 s e 6,23 s | 1,97 | passa | reprova | reprova |
| conformidade | fixo, 12 s | 12,25 s e 12,24 s | 1,00 | passa | reprova | reprova |
| conformidade | quadrático, 2 s em mil palavras | 2,24 s e 0,19 s | 11,86 | reprova | passa | passa |
| parecer | nenhum | 0,19 s e 0,14 s | 1,34 | passa | passa | passa |
| parecer | linear, 12 s | 12,20 s e 6,16 s | 1,98 | passa | reprova | reprova |
| parecer | fixo, 12 s | 12,18 s e 12,14 s | 1,00 | passa | reprova | reprova |
| parecer | quadrático, 2 s em mil palavras | 3,58 s e 1,60 s | 2,24 | passa | reprova | passa |

1. **O autor está certo: o custo fixo e o linear saem deste teste.** Nos dois hooks, uma decisão de 12 s passa. O quadrático tem um ganho e uma perda: no `conformidade` o teste novo pega o que os 3 s não pegavam; no `parecer`, com mil palavras, o custo fixo de 1,6 s esconde um quadrático de 2 s.
2. **Por que não bloqueia.** O diff não toca hook, vigia nem prazo. Em produção, o vigia recusa a decisão lenta antes dos 10 s, e os `test_t_vigia_*` seguem iguais. Sobram a plataforma sem `SIGALRM` (`hooks/_comum.py:2886`) e o passo nativo que o alarme não interrompe, que o parecer de segurança mediu. Os dois dependem de uma mudança futura nos hooks; o pior caso de hoje foi de 1,68 s aqui.
3. **O teto absoluto folgado resolve? Em boa parte, sim (A1).** Com 8 s, a queda que motivou o PR (4,38 s) cabe com folga de 1,8 vez, e a menor de até três tomadas tira o pico de carga. Os quatro casos de 12 s da tabela voltam a reprovar. Não é garantia: um executor 1,8 vez mais lento que o pior já visto ainda o derrubaria. O aumento que fica entre 3 s e 8 s continua sem quem o pegue aqui.
4. **Testes.** `test_t_orcamento_por_numero_de_palavras` (pior CPU de 1,68 s, maior crescimento de 1,71 vez, para o limite de 3) e `test_t_orcamento_reprova_o_custo_quadratico`: os dois OK em 252 s, com a máquina carregada.

afrouxamento real: sim. O teste deixa de reprovar o aumento do custo fixo e do linear, que o teto em segundos reprovava, e nenhum outro teste cobre toda essa faixa. Nenhum controle em produção muda. O A1 estreita a perda, mas não a zera: entre 3 s e 8 s ela fica. Pelo `R-DECISAO`, item (d), o PR pede o rótulo.

CI lido com `gh pr checks 1844` no `commit:`: verde, com as dez partes da suíte; pendente só `bateria (espera parecer)`.

- ci: 925188b96330252612c73387776e4df95ef1e92b verde
