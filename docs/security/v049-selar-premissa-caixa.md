---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissa-caixa
commit: 157eed309c1a962fd60cb1d1a73b3c31f0eb3221
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (pergunta aberta sem caixa e exceção do rótulo, PR 1295, E1.832, volta 1)

Gatilhos: controle do Forge (`bin/forge-check`, `brief selar` via `premissa_da_pergunta_aberta`).

- ci: head 157eed30: suíte 10/10, verificações longas, instalação, teto de pulados, `árvore já provada na develop` e `catraca (conferência)` verdes (runs 47890171240 e 47890268505). `bateria (espera parecer)` e `catraca (espera rótulo)` esperam o parecer e o rótulo.
- delta lido: `forge-check parecer delta` (ae5dba10..157eed30); no domínio, só `bin/forge-check:10408-10427`: `so_avisa` passa a exigir `afrouxa-regra` como palavra (`(?<![\w-])afrouxa-regra(?![\w-])`, sem caixa) em `p["pergunta"]`, o literal entre aspas depois da seta (`bin/forge_dono.py:591`); sem literal, a string vazia reprova. O padrão fica como texto e compila só no uso. Sem rede, subprocesso nem escrita nova.
- rodado aqui: `python3 -m unittest tests.test_selo_e_entrega.SelarPerguntaAberta` (12 testes, OK) e 10 sondas locais sobre esse harness.

Rodada anterior (ae5dba10):
- A1 (`rótulo` solto dá só aviso): fechado. S1 a S3 refeitas no head reprovam (rc=1, premissa sem aviso) e viraram teste (`test_afrouxa_regra_de_negocio_com_rotulo_reprova`, `test_afrouxa_regra_com_rotulo_so_no_contexto_reprova`, `test_afrouxa_regra_de_guarda_com_rotulo_de_excecao_reprova`). Não sobra grafia que só avisa sem `afrouxa-regra` no literal: `RÓTULO`, `rotulou` e `rotulo` no contexto, `afrouxa-regrax`, `afrouxa_regra`, hífen não separável, a palavra depois do fecho das aspas e a fala sem seta reprovam (rc=1). Só avisam o literal com a palavra (em qualquer caixa) e, pelo `.+` guloso do literal, a palavra entre aspas depois de uma seta no contexto (`x → "afrouxa-regra" y → "E1.1: ..."`): é a palavra escrita, afirmação explícita e auditável, o resíduo aceito no parecer anterior.
- A2 (`tipo=afrouxa-regrax`, do PR 1293): segue cartão, não explorável (o literal ainda precisa da palavra); sem mudança de critério.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, a classe de teste tocada, 10 sondas locais, `gh pr checks`. Varredura de segredos e de workflows não se aplica (o delta não toca workflow, dependência nem segredo).
