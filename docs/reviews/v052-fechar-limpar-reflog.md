---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-limpar-reflog
commit: 748e71af3288097dd03708df617a0ff8c3172b48
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, limpeza do fechamento e o reflog do clone (PR 1941, E900.743, terceira passada)

afrouxamento real: não. A conferência do reflog ficou mais estreita: toda linha que ela aceita agora já era aceita antes, e o byte nulo é um motivo a mais para o clone ficar. Nenhuma condição antiga saiu.

## Parecer
Aprovado, sem achado. O recomendado da segunda passada está resolvido nas duas formas.

**Delta lido.** De `e33228a28bd7e59cebba1a3b90a31984cc8d5884` ao head, fora o que veio da `develop`: só o commit `73d9936e98d1d15e02d137ed8cc26ee4700d7d62`, em `bin/forge-fechar`, `tests/test_fechar_limpar_clone.py`, `tests/mutantes/v052-fechar-limpar-reflog-5.json` e o fragmento. O merge que é o head não mudou esses arquivos.

**O recomendado da passada anterior.**
- Sha de outro tamanho: o formato passa a usar o tamanho do repositório, lido do git. Se o git não o diz, vale 40, e o reflog de sha256 não casa: o clone fica.
- Byte nulo: o arquivo é comparado com ele mesmo sem os nulos; qualquer diferença segura. Falha do `tr` ou do `cmp` também segura.

**A cópia sem nada único segue saindo.** Em sha1, com reflog de várias operações, autor com acento e commit desfeito vazio; em sha256, no teste novo do item. Em sha256, a cópia com conteúdo só no reflog fica.

**Sondas.** Cinco, em clones descartáveis, todas com o resultado esperado: o caso legítimo em sha1 sai; ficam o conteúdo único em sha256, a linha com sha de 40 em repositório sha256, o nulo no começo do arquivo ou no fim da mensagem, e a conferência com `cmp` ou `tr` falhando.

**Testes e guardas.** Cada guarda nova tem teste de comportamento e mutante declarado; o ambiente refeito em sha256 é apagado no fim do teste.

**Custo.** São dois processos curtos a mais por arquivo de reflog, só no clone que passou por todas as outras condições. O PR diz que o tempo a mais não foi medido; não o medi.

**Provas.** `python3 -m unittest tests.test_fechar_limpar_clone`: 79 testes, OK. A suíte e a mutação são as do CI, com os cinco arquivos de mutantes do item verdes.

- ci: 748e71af3288097dd03708df617a0ff8c3172b48 verde
