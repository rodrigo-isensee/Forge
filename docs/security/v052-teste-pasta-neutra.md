---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-teste-pasta-neutra
commit: bbac7cc01b1cc28caac522ffe1e210acb629a6e6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, teste da pasta neutra sem depender da ordem (E900.1340, PR 2036)

**Veredito:** aprovado, sem achado. Só mudam `tests/test_forge_git.py`, a spec `tests/mutantes/v052-teste-pasta-neutra.json` e o fragmento; nenhuma linha de produção.

- afrouxamento real: não. As duas asserções são as mesmas e a guarda segue provada; só muda de onde o teste lê o valor.
- ci: bbac7cc01b1cc28caac522ffe1e210acb629a6e6 verde

Gatilhos: nenhum da lista da R-SEGURANCA.

## Achados

## Sondas

## Respostas do brief
- **Alguma guarda do ponto único do git ficou sem prova?** Não. Nenhum teste saiu. A pasta neutra continua conferida em `tests/test_forge_git.py:351`: as três últimas partes do caminho e ficar fora da pasta temporária. Com a pasta neutra levada para a temporária (o mutante da spec), o teste declarado e o teste novo reprovam.
- **A carga própria troca a pasta neutra dos outros testes?** Não. `tests/test_forge_git.py:25` registra o módulo com outro nome. Com um valor sentinela posto antes no `forge_git` do processo, a importação do teste manteve o mesmo objeto e o sentinela.
- **O teste novo grava fora da pasta temporária ou no HOME real?** No HOME, não: com um HOME sentinela, nada apareceu nele nem na temporária. Na árvore do repositório, só o cache de código compilado, ignorado pelo git, como em qualquer execução dos testes.
- **O teste novo prova o defeito?** Sim. Na ordem que caía, o teste da base reprova e o do head passa.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação e o job de mutação da spec deste diff terminaram verdes. Do job de mutação foi lido o resultado, não o log; a reprovação do mutante foi reproduzida à parte, numa cópia descartável. Aqui rodou só `tests/test_forge_git.py`: 25 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do diff e sondas locais, sem rede.
