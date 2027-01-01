---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-ensaio-e-sinal
commit: 6a97cac747e7fe1f5ee90ea4419060fcfe9dbe2f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052

PR 1993, etapa E900.1056: revalidação só do delta desde f1175a36a em `bin/forge-copia`. Os três recomendados da rodada anterior estão resolvidos, e o delta não traz achado novo.

- ci: 6a97cac747e7fe1f5ee90ea4419060fcfe9dbe2f verde
- afrouxamento real: não. A busca do PR passa a ignorar uma chave de config que antes valia, e o `--seco` ganha uma recusa. A rodada que apaga confere o mesmo que antes.

## Sondas

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief.

## Achados anteriores
- **A1, fechado** (`bin/forge-copia:1535`). A opção fixa vai em toda a busca do PR, no ensaio e na rodada real. As mesmas sondas que reproduziam o caso em f1175a36a não o reproduzem mais, com e sem base de objetos na cópia, no `limpar`, no `varrer` e no `--enviadas`. Fecha também o caso da rodada real, que já existia na develop. A lista permitida da config local segue igual e vem antes.
- **A2, aceito como limite declarado** (`bin/forge-copia:105`). O comportamento é o mesmo, e o texto da ajuda e o do PR são fiéis ao caso reproduzido: o ensaio diz que sairia, a rodada real segura, nada se apaga.
- **A3, fechado** (`bin/forge-copia:3037`). O `--seco` recusa com saída 2 antes de julgar qualquer cópia, diz a correção e não deixa nada na pasta temporária. A rodada real, que não usa a pasta, segue igual.

**Onde a opção vale.** Ficar fora do `BLINDADO` não deixa aberta outra chamada na limpeza: a busca do PR é o único `fetch` que a ferramenta faz numa cópia. A criação e a atualização da base rodam sem a config do usuário e sem a do principal (sondado). A criação da cópia não mudou neste PR e se comporta como na develop.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Feito: leitura do delta, `tests/test_copia_ensaio_e_sinal.py` (17 testes, verde) e sondas em cópias, remoto e `gh` fictícios, na develop, em f1175a36a e no head. A suíte e a mutação são as do CI. Nenhuma varredura de segredo ou de dependência foi rodada à mão; o delta não traz dependência.
