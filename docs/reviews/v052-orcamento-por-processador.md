---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-orcamento-por-processador
commit: 3db4dcce0822124b3086b75567579cbf120c294b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, orçamento de 1 MB por tempo de processador (E900.1373)

## Parecer
Aprovado, sem achado. O PR 2040 faz só o que o item 13 da decisão de 30/12 pede.

- Escopo: a medida passa do relógio para `time.process_time()`; o limite de 0,5 s e os quatro corpos de 1 MB são os mesmos. O hook não muda.
- Caminho medido: lido em `hooks/conformidade.py`, de `acrescenta_decisao` a `linhas_de_decisao`, não abre processo filho; nenhum custo de processador fica fora da conta.
- Espera: `test_orcamento_nao_conta_a_espera` põe 0,6 s parado em cada leitura e confere as quatro leituras; passaria do limite pelo relógio.
- Leitura cara: `test_orcamento_reprova_a_leitura_quadratica` exige a falha pela mensagem do limite. Medido aqui, o laço quadrático sozinho gasta 3,8 s de processador num corpo de 1 MB, longe dos 0,5 s.
- Mutante declarado em `tests/mutantes/v052-orcamento-por-processador.json`: aponta só `test_orcamento_de_um_mega`; o job de mutação do CI passou no head. Não o rodei à mão nem li o log do job.
- Execução local: `tests.test_decisao_a_mao_recusada`, 19 testes, OK, com a carga da máquina em 24.

afrouxamento real: não no hook, que recusa o mesmo que antes. O teste deixa de acusar demora sem gasto de processador (espera de disco ou de outro processo), que é o efeito pedido na decisão e está declarado no PR.

- ci: 3db4dcce0822124b3086b75567579cbf120c294b verde
