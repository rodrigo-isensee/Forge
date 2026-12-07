---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissa-caixa
commit: ae5dba1027447dacaac67e324babf4b76938a042
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (pergunta aberta sem caixa e exceção do rótulo, PR 1295, E1.832)

Gatilhos: controle do Forge (`bin/forge-check`, `brief selar` via `premissa_da_pergunta_aberta`).

- ci: head ae5dba10: suíte 10/10, baterias, instalação, teto de pulados e `catraca (conferência)` verdes (runs 47873305288 e 47873643800). O `catraca` vermelho do run 47873305188 é a 1.ª conferência do texto do PR, refeita verde no 47873643800; não é de segurança. `bateria (espera parecer)` e `catraca (espera rótulo)` esperam o parecer e o rótulo.
- delta lido: `git diff 399f3d81..ae5dba10`: `bin/forge-check` (expressão da etapa com ignorar caixa; `so_avisa` exige `r[óo]tulo` em todo o corpo da pergunta), dois testes novos em `SelarPerguntaAberta`, o arquivo `tests/mutantes/v049-selar-premissa-aberta.json` (duas guardas novas: a caixa e o rótulo) e o fragmento do changelog. Sem rede, subprocesso nem escrita nova.
- rodado aqui: 11 sondas locais sobre o harness de `tests/test_selo_e_entrega.py` (`SelarPerguntaAberta`).

Rodada anterior (parecer do PR 1293, `docs/security/v049-selar-premissa-aberta.md`):
- A1 (etapa em minúscula): fechado. `bin/forge-check:10416` com `re.I`; teste `test_etapa_em_minuscula_na_pergunta_reprova` e guarda no arquivo de mutantes. Sondas sem falso positivo: `e1.1.2` e `e1.10` com Cobre `E1.1` selam (rc=0, sem premissa).
- A2 (`tipo=afrouxa-regrax`): segue aberto como cartão, não explorável (S7 abaixo deu só aviso, rc=0); sem mudança de critério.
- A3 (tipo escolhido por quem pergunta): não fechado. A palavra `rótulo` em qualquer ponto do corpo (contexto, literal, opção) devolve a exceção; vira A1 desta rodada.

## Achados
- A1 (bloqueante) bin/forge-check:10421 · critério mudou: o PR declara que a de negócio marcada afrouxa-regra recusa o selo; S1 a S3 provam o contrário. `rótulo` solto em qualquer ponto do corpo dá só aviso e rc=0. Correção: exigir `afrouxa-regra` como palavra no literal após a seta; sem literal, reprova.

## Sondas
- S1 · tipo=afrouxa-regra → "E1.1: o rótulo do campo fica Nome ou Apelido? 1a) Nome 1b) Apelido" (pergunta de negócio, Cobre E1.1) · espera: rc=1, premissa sem aviso · obtido: rc=0, aviso: premissa
- S2 · tipo=afrouxa-regra · ver rótulo depois → "E1.1: f ou g? 1a) f 1b) g" (rótulo só no contexto, fora do literal) · espera: rc=1 · obtido: rc=0, aviso: premissa
- S3 · tipo=afrouxa-regra → "E1.1: libero a guarda antes do trabalho (o rótulo de exceção)? 1a) sim 1b) não" · espera: rc=1 · obtido: rc=0, aviso: premissa

## Detalhe dos achados
A1. Evidência: `bin/forge-check:10421` procura `r[óo]tulo` em `p["texto"]`, o corpo inteiro da fala (contexto antes da seta, literal e opções), sem limite de palavra. Sondas: S1 a S3 (acima) e, no mesmo sentido, `rotulou`, `RÓTULO` e `rotulo` sem acento dão só aviso; `ro` com acento combinante reprova (lado seguro). Caminho: o mesmo papel que pergunta é o que sela; "rótulo" é palavra comum (rótulo de campo, de tela, de exceção) e já aparece em pergunta de exceção antes do trabalho no próprio pedido (pergunta de 2026-12-06 06:07, opção 1c, "o rótulo de exceção"). Basta errar o tipo (já o caso de A3) com uma pergunta que fale de rótulo, de propósito ou não, para o brief ser selado antes da DECISÃO DO DONO, o que o controle e a docstring da própria função (exceção ou guarda liberada antes do trabalho reprova) dizem barrar. Severidade baixa (mesma de A3), bloqueante pelo critério: requisito declarado do PR provado falso no delta, em controle com gatilho. Correção mínima: `so_avisa` só com o tipo `afrouxa-regra` e o literal (`p["pergunta"]`, o texto entre aspas após a seta) contendo `afrouxa-regra` como palavra (`(?<![\w-])afrouxa-regra(?![\w-])`); quando a fala não tem literal entre aspas, `p["pergunta"]` é o corpo inteiro e começa por `tipo=afrouxa-regra`, então esse caso reprova sem procurar (ou procure no corpo sem o prefixo do tipo). Testes: S1, S2 e S3 reprovando; o caso de `test_pergunta_de_afrouxa_regra_so_avisa` passa a citar `o rótulo afrouxa-regra` no literal, como as perguntas reais de rótulo do pedido (07/12 08:59 e 10:54). Resíduo aceitável: quem escreve `afrouxa-regra` no literal de uma pergunta de negócio faz uma afirmação explícita e auditável. Esforço P. Dono: autor da E1.832.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, 11 sondas locais sobre o harness dos testes, `gh pr checks`. Varredura de segredos e de workflows não se aplica (o delta não toca workflow, dependência nem segredo).
