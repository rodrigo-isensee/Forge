---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-preserva-escondido
commit: a643141a5d078ee8092333ad247e98bc903fdae3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, volta de versão preserva o arquivo escondido (E900.450, PR 1810)

**Veredito:** aprovado, com uma recomendação não explorável. **Afrouxamento real: não:** em relação à `develop`, a volta passou a gravar em menos arquivos, e nenhuma regra, guarda ou asserção de teste saiu. A troca do teste citado numa spec de mutação antiga aponta para um teste novo que prova a mesma guarda.

Gatilhos: nenhum da lista da R-SEGURANCA.

## Achados
- A1 (recomendado) bin/forge-voltar-versao:60 · não explorável: se o item marcado foi trocado no disco por um que não é arquivo comum nem pasta (fila nomeada), a comparação espera sem prazo; na `develop` a volta parava com erro. Tratar como mudança o que não é arquivo comum, antes de comparar.

## Sondas

## Respostas do brief
- **A leitura do disco sai do projeto por atalho?** O arquivo marcado que virou atalho não é lido através dele: só o texto do atalho é comparado (`bin/forge-voltar-versao:56`), e o destino fica intacto. Nas sondas com atalho, o conteúdo de fora não apareceu na saída nem entrou no projeto. A comparação só calcula o resumo do conteúdo, sem mostrá-lo.
- **Nome hostil segue escapado?** Sim, na lista nova (`bin/forge-voltar-versao:129`): quebra de linha, tabulação, controle, inversão de direção e separador de linha saíram como `\uXXXX`. Curinga no nome não alcançou outro arquivo.
- **A falha na leitura das marcas não copia nada?** Sim (`bin/forge-voltar-versao:118`): com o índice ilegível de verdade, sem dublê, a volta saiu 1, disse que não copiou, e o arquivo da pessoa e o `.forge/versao` ficaram iguais.

## Outros casos exercitados
- Arquivo marcado trocado por pasta: fica como está e é listado.
- Pessoa noutra branch, em que o arquivo marcado difere do da `develop`: o git recusa a troca, e nada é copiado.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação e as três specs de mutação do diff terminaram verdes; só `bateria (espera parecer)` estava pendente. Aqui rodaram só `tests/test_voltar_versao_escondido.py` e `tests/test_voltar_versao_esparso.py`: 29 testes, verdes. As sondas próprias usaram repositório de brinquedo e foram comparadas com a base da branch.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Limite declarado pelo autor: a mudança escondida só de permissão ainda é sobrescrita, como na `develop`. Ferramentas: leitura do código e sondas locais. Este parecer cobre o delta do PR, não o comportamento que já existia. Versões mais antigas do git não foram reproduzidas.
