---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-salvar-com-git-rm
commit: e3d8bdc1f926d6fed8ad3b254d370081a8ccda0f
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052 E900.148 (PR 1752, salvamento com arquivo removido ou renomeado)

Gatilhos: controle do Forge (`hooks/salvar.py`, que roda fora do sandbox sobre cópia escrita por agente).

## Afrouxamento real
**Não.** A única mudança no hook é o filtro de `hooks/salvar.py:163`: o que não está no disco deixa de ir ao `add`. Tudo o que está no disco segue passando por ele. A lista de configuração permitida, as opções fixas do git, o escopo e a exclusão dos repositórios aninhados não mudaram.

## Respostas
Comparei o head com o comportamento da develop em 23 montagens, em repositórios descartáveis.

1. **O que o estudo manda recusar segue recusado?** Sim. A pasta removida que vira link é recusada nas duas versões, com o destino fora ou dentro da cópia, e nada é gravado. O arquivo ignorado que saiu do índice e continua no disco também segue recusado.
2. **Entra arquivo de fora do escopo?** Não, em nenhuma das montagens. O que é de fora e estava preparado continua preparado; o não rastreado continua fora do índice. Nome com curinga remove só o arquivo desse nome.
3. **Algo recusado passou a ser aceito além do pretendido?** Não. O que passou a ser salvo é a remoção (arquivo, pasta, troca de nome, submódulo) e o resto do escopo que ela impedia de salvar. Nenhum conteúdo de fora da cópia nem ignorado entrou em commit, e nenhum repositório aninhado foi aberto.
4. **Os testes seguram as guardas?** Sim. `tests/test_salvar_git_neutro.py:229` prende a recusa do link, inclusive com destino quebrado; `:205` prende o que é de fora do escopo; `:197`, `:214` e `:221` prendem a correção. Os cinco mutantes de `tests/mutantes/v052-salvar-com-git-rm.json` cobrem o filtro, a conferência no disco, o `add` sem caminho e a lista do commit; o job de mutação do CI, que reprova com mutante vivo, está verde.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui: os 19 testes do arquivo mudado, OK, e as 23 montagens nas duas versões. A versão da develop foi reproduzida com o filtro desligado no mesmo código, que é a única diferença entre as duas. Suíte e mutação: só no CI. Varredura de segredo e de dependência à parte: não se aplica, o diff não toca nenhuma das duas.

- ci: e3d8bdc1f926d6fed8ad3b254d370081a8ccda0f verde
