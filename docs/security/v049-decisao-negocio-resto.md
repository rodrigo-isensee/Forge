---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-resto
commit: b10a4f4b979a96ae0abb196c898cadc1874ad7d0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049, trava de decisão de negócio no devops-engineer (PR 1604), revalidação

Gatilhos: controles-do-forge (texto de instrução de agente: a trava de decisão de negócio do `R-DECISAO`).

Volta por delta. A rodada anterior (head `0d912de9`, aprovada) fica no git; aqui só o delta até o head `b10a4f4b`.

Delta lido (`forge-check parecer delta`: no domínio, só `agents/devops-engineer.md`):
- `0d912de9..0153e168` (E1.3009, E1.3012): `agents/devops-engineer.md:17` passa a dizer "teste de negócio (`kanban-scrum`) por achado: sim ou dúvida, `(negocio)` ao dono pelo Jarvis, sem cartão", igual aos outros portões; o resto do arquivo é encurtamento de redação sem guarda a menos (aprovação do dono na promoção, rollback testado, `R-CUSTO`, `R-VERIFY`, `R-CONFORMIDADE` seguem). Teste novo `tests/test_teste_de_negocio.py:52` guarda a frase.
- `0153e168..b10a4f4b`: só o merge da develop (`ee4eb34d`, já na develop; PRs 1602, 1605, 1607, 1610). Merge limpo: a árvore do head é a do `git merge-tree` automático (`4e1658fb`), sem resolução à mão. Em controle do Forge entram `bin/forge-check` (recusa do `brief gerar` com a base local atrasada) e `hooks/vigia.py` (linha `gargalo` no aviso do time parado), relidos: só apertam ou informam, sem guarda a menos; já revisados nos PRs deles.

## Achados

## Sondas

## Detalhe dos achados
- Rodada anterior: sem achados; nada reaberto.
- Afrouxamento: o afrouxamento não é real. Nenhum trecho de `invariantes` nem frase de teste saiu, nenhuma regra perde texto; o delta acrescenta uma guarda (o teste da frase do devops). A `catraca` e a `catraca (conferência)` passaram no head.

Teste de negócio (`kanban-scrum`): não; o diff não muda tela, API, quem vê, dado guardado nem regra de negócio de projeto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `b10a4f4b` (run 50592652027, `headSha` igual ao head, conclusão success; `gh pr checks 1604`): as 10 partes da suíte, `bateria (passos)`, `(pareceres)`, `(python 3.14)`, `(verificações longas)`, `(suíte verde, falta parecer)`, `instalação (python 3.14)`, `teto de pulados`, `catraca`, `catraca (conferência)`, as duas de `mutação` e `árvore já provada na develop` em pass; os pulados são os jobs de push na develop; o pendente é `bateria (espera parecer)`. Não rodei teste local: o CI do head cobre o delta. Ferramentas: leitura do diff e `git merge-tree`; o varredor de segredos não está no PATH (lacuna; o delta não traz segredo); varredor de workflow não se aplica (sem workflow no delta).
