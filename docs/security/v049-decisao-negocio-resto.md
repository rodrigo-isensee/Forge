---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-resto
commit: 0d912de9f69fa8210216c62dd48cda65e52e7c4b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049, trava de decisão de negócio no devops-engineer (PR 1604)

Gatilhos: controles-do-forge (texto de instrução de agente: a trava de decisão de negócio do `R-DECISAO`).

Escopo: o diff `origin/develop...0d912de9` (base `5c7addc9`): `agents/devops-engineer.md` (itens 4 e 6) e o fragmento `changelog.d/v049-decisao-negocio-resto.md`. `agents/jarvis.md` igual à develop (sem diff). A pergunta: o texto novo abre caminho para o time decidir negócio sem o dono, ou tira alguma guarda?

## Achados

## Sondas

## Detalhe dos achados
- Item 6 (`agents/devops-engineer.md:17`): acrescenta ao `(negocio)` o destino "sim ou dúvida, ao dono sem cartão", o mesmo que `agents/security-engineer.md:35`, `agents/ux-designer.md:28` e a skill `kanban-scrum` (`skills/kanban-scrum/SKILL.md:78`) já dizem. Aperta a trava (o devops não abre cartão de negócio nem decide por conta própria); nenhuma frase anterior saiu.
- Item 4 (`agents/devops-engineer.md:15`): só encurta a redação do rollback ("reimplanta a anterior; migração com volta, do dev da stack"); o requisito (rollback escrito e testado, migração com volta e dono dela) fica. Sem efeito de segurança.
- Fragmento do changelog: texto, sem segredo nem forma de chave.
- Afrouxamento: o título do PR não traz `afrouxa-regra` e a `catraca` passou; o afrouxamento não é real: nenhum trecho de `invariantes` nem frase literal de teste saiu (as frases do `tests/test_teste_de_negocio.py` seguem; suíte verde), nenhuma regra perde texto.

Teste de negócio (`kanban-scrum`): não; o diff não muda tela, API, quem vê, dado guardado nem regra de negócio de projeto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `0d912de9` (`gh pr checks 1604`): as 10 partes da suíte, `bateria (passos)`, `(pareceres)`, `(python 3.14)`, `(verificações longas)`, `(suíte verde, falta parecer)`, `instalação (python 3.14)`, `teto de pulados`, `catraca`, `catraca (conferência)`, `mutação` e `árvore já provada na develop` em pass; os pulados são os jobs de push na develop; o pendente é `bateria (espera parecer)`. Não rodei teste local: o delta é texto e o CI cobre os módulos tocados. Ferramentas: leitura do diff e busca das frases; o varredor de segredos não está no PATH (lacuna; o delta não traz segredo); varredor de workflow não se aplica (sem workflow no delta).
