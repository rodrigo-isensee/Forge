---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-autoria-corpus
commit: ba3f936309fa101d8dc64988689a3fd631afc3b8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, testes de autoria e do corpus da plataforma (E900.665)

## Parecer
Aprovado, sem achados. O diff só tem testes e o fragmento do changelog; nenhuma ferramenta muda.

- ci: ba3f936309fa101d8dc64988689a3fd631afc3b8 verde

afrouxamento real: não. Nenhum script, hook, regra ou lista de protegidos muda, e as conferências dos dois testes ficam iguais ou mais fortes, pelos motivos abaixo.

### Valor esperado trocado no teste do corpus
A troca é a do objetivo. O teste antigo comparava literais com eles mesmos e passava com qualquer `bin/forge-fechar`. No novo:
- as três sondas seguem cobertas: o fechado sem merge não vem pelo commit (S1), o aberto vem (S2) e a lista da branch traz o fechado (S3); número, estado, base, `merged_at` e sha gravados são os mesmos, agora comparados com a resposta do `gh` falso;
- o script roda sobre os PRs gravados: recusa quando o fechado tem o sha da branch e mescla uma vez quando os sha são os gravados. Por leitura de `bin/forge-fechar:1527`, voltar ao endpoint do commit derruba a recusa, e tirar a comparação do sha derruba a mescla; é o que a tabela do autor no PR relata.

Limite, sem ajuste a pedir: o `gh` falso não filtra por sha nem por branch, então as sondas provam o modelo do falso (o que cada endpoint omite), não a busca da plataforma.

### Método `gh_falso`
`check=True` faz a chamada recusada levantar exceção, onde a função antiga devolvia texto vazio. Sonda executada: caminho fora da forma aceita levanta `CalledProcessError` com saída 64. O teste vizinho que usava a função antiga mantém as duas comparações, com os mesmos valores.

### Casos da área sem o Forge
O registro só cresce, e `antes` é lido depois de montar o clone e antes de publicar; nenhum envio do próprio caso fica fora da conta. As conferências do código de saída e da mensagem seguem iguais. Sonda executada, que o PR declarava não exercitada: um envio indevido simulado no segundo caso, com o código de saída certo, derruba só esse caso, e os outros oito passam.

### Execução
`python3 -m unittest tests.test_autoria_clone tests.test_fechar_checks_do_head`: 72 testes, OK. A suíte inteira e a mutação são as do CI; as três mudanças de ferramenta da tabela do PR são prova do autor e não foram refeitas aqui.
