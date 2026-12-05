---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-contador-quadro-vazio
commit: 78cf2331a8029095198e7aa21e93bffbc608e1be
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 E1.296 (PR 1196, recibo com quadro sem cartões)

## Gatilhos
Gatilhos: controle do Forge (hooks/recibo.py, hook Stop que impõe a linha do contador)

## Resumo
Delta lido (b37f63f1..78cf2331): `hooks/recibo.py`, `tests/test_hook_recibo.py`, o fragmento do changelog e a spec de mutantes.

O P livre só nasce quando a última saída do contador da rodada diz `0 abertos` (hooks/recibo.py:83). Mesmo então a fala precisa casar a forma inteira (`LINHA.fullmatch`) e começar com `<versão>: N de T · para fazer: ` da saída (hooks/recibo.py:103-104): versão, N e T seguem impostos, e o prefixo termina em ` · para fazer: `, então `7 de 200` não passa por `7 de 20`. Com cartões (`abertos > 0`) o cálculo do P é o de antes (hooks/recibo.py:83). Provas: `test_quadro_sem_cartoes_ainda_impoe_a_versao_e_a_forma` (versão errada, P não numérico e fala sem linha voltam), `test_quadro_sem_cartoes_nao_impoe_o_para_fazer`, `test_quadro_sem_cartoes_depois_do_bom_tambem_nao_impoe`; `tests.test_hook_recibo` rodado na cópia: 39 OK.

Contador forjado: quem consegue pôr `backlog: 0 abertos` na saída da chamada (texto acrescentado ao comando, que o `CONTADOR` da linha 27 aceita, ou `--quadro` apontado para um arquivo vazio) já conseguia, na base, forjar `backlog: K abertos (Pronto para fazer P)` com qualquer P. O PR não abre capacidade nova: a forja de P já existia e a de versão continua barrada pelo prefixo. Nada afrouxa regra com ID; o recibo antes do agente e o idioma não mudaram.

Fora do delta (vira cartão, não bloqueia): a linha do contador aceita qualquer saída de um Bash cujo comando contenha `forge-contador ... --quadro`, inclusive com texto acrescentado; amarrar o quadro ao caminho canônico e à saída do próprio binário fecharia a forja de P e de versão de uma vez.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura estática do diff e `tests.test_hook_recibo` (39 OK); sem suíte nem mutação local (ordem do dono, 04/12). CI do head 358ffe0f (código igual ao 78cf2331; só pareceres de review e QA depois): as 10 partes da suíte, as baterias, a instalação, o teto de pulados e a catraca em pass; `bateria (espera parecer)` aguarda este parecer.
