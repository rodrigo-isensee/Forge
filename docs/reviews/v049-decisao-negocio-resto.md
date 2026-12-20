---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-resto
commit: 0d912de9f69fa8210216c62dd48cda65e52e7c4b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.2999, PR 1604, decisão de negócio no devops)

Escopo lido: diff `5c7addc93..0d912de9f` (base do brief ao head), dois arquivos: `agents/devops-engineer.md` (itens 4 e 6) e `changelog.d/v049-decisao-negocio-resto.md`. Classe C; sem código executável, sem guarda nova, sem mutante a declarar.

## Achados

- A1 (recomendado) agents/devops-engineer.md:17 · "sim ou dúvida, ao dono sem cartão" perdeu o antecedente (o teste de negócio da skill `kanban-scrum`, por achado) e o "pelo Jarvis" do pedido; os 4 agentes de PARECERES citam a skill. Teste de negócio: não.
- A2 (recomendado) changelog.d/v049-decisao-negocio-resto.md:2 · o fragmento já diz que o jarvis.md fica sem texto novo, mas o título do PR 1604 segue "em jarvis e devops"; acertar o título antes do merge. Teste de negócio: não.

## Sondas

## Parecer
Aprovado. Conferências do brief:
- `agents/jarvis.md` igual à `develop`: `git diff origin/develop 0d912de9f -- agents/jarvis.md` vazio. O conteúdo da E1.2971 que saiu do núcleo (não despachar, não juntar nem aceitar como recomendado sem `DECISÃO DO DONO`; "decisão do time" é `ERRO-JARVIS:`) está em `skills/kanban-scrum/SKILL.md:78`, que o Jarvis lê antes de mover cartão (`tests/test_teste_de_negocio.py`, `test_o_jarvis_espera_o_dono_e_le_o_teste_na_skill`).
- Item 6 do devops: negócio é `(negocio)`, sim ou dúvida ao dono, sem cartão (`R-DECISAO`), como o pedido quer; a forma mais curta perde clareza (A1), não sentido.
- Frases literais: as do volta 2 (item 5 "uma vez por release", "junte os commits", "motivo escrito"; item 6 "com o motivo"; "depois de publicá-lo") voltaram ao texto da `develop`; os 10 trechos de `invariantes` de `agents/devops-engineer.md` em `tests/config.json` seguem presentes (o diff não toca nenhum).
- Teto: `test_orcamento_instrucao`, `test_metricas_texto` e `test_teste_de_negocio` passam no CI do head (partes 1 a 10 verdes).
- Afrouxa-regra: o título não traz a marca e a catraca está verde. Afrouxamento real: não. Contra a `develop`, o devops só ganha a frase do `(negocio)`; o item 4 (rollback) é reescrito com o mesmo sentido (reimplantar a anterior; migração com volta, do dev da stack); nenhum invariante, ID de regra ou teste sai.
- Tamanho (H1): 2 linhas trocadas em texto de agente, um comportamento.

A1 e A2 não devolvem (`R-REVIEW`); A2 é texto do PR, do `tech-lead` na integração.

- ci: 0d912de9f69fa8210216c62dd48cda65e52e7c4b verde
run 50578347008, `gh pr checks 1604` verde fora `bateria (espera parecer)`, que espera os pareceres.
