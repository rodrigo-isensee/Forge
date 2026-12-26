---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-init-lista-conferida
commit: 8852221543bbeba09b2bf7aa51c6969dfcb49aeb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, o que o forge-init cria fora do modelo é a lista dos destinos conferidos (E900.218, PR 1770)

## Achados
- A1 (recomendado) tests/test_forge_atualizar_extra_marketplaces.py:496 · a comparação só vê arquivo ou link que passa a existir: pasta vazia nova e regravação de arquivo que já existia não entram na conta; diga isso na docstring e no corpo do PR, que também não cita a exclusão do `.git`

## Sondas

## Parecer
**Aprovado.** Faz o que a etapa pede, só com teste: 71 linhas, uma spec e o fragmento. Atende ao A2 do review do PR 1750. O achado não segura a entrega.

afrouxamento real: não. Comparado com a develop, `bin/` não muda, nenhum teste saiu nem ficou mais frouxo; só entram dois testes.

- ci: 8852221543bbeba09b2bf7aa51c6969dfcb49aeb verde

### A lista confere com o que o `forge-init` cria e confere hoje?
Sim, por leitura do comando inteiro e pelo teste verde.

| Criado fora do modelo | Modo | Conferência em `bin/forge-init` |
|---|---|---|
| arquivo de versão | os dois | linha 188 |
| os quatro arquivos da pasta de estado | os dois | linha 189, pela pasta |
| `.gitignore` | padrão | linha 193 |
| `.claude/settings.local.json` | `--sem-versionar` | linha 185 |

A config conferida na linha 191 não aparece na lista, e está certo: ela vem do modelo. A recusa dela já tem teste em `tests/test_forge.py:981`.

### Gravação nova derruba o teste, nos dois modos?
Sim para arquivo ou link novo no projeto ou no HOME de teste: a comparação é de igualdade entre conjuntos, e cada modo roda num projeto próprio. Também cai se um destino da lista deixar de ser criado. Ficam de fora os casos do A1, o interior de `.git` (dito na docstring) e o que só acontece em projeto antigo ou com `--forcar` (dito no corpo do PR).

### É simples de manter?
Sim. A lista é um dicionário curto, sem ler a fonte do comando nem repetir a lógica dele; o que vem do modelo é lido da pasta do modelo. Destino novo é uma entrada, e o segundo teste cobra que ela seja mesmo recusada, então pôr o nome na lista sem conferir o destino não basta. Esse segundo teste repete em parte os casos de link de `tests/test_forge.py`; a repetição se justifica, porque aqui os casos saem da própria lista.

### Os mutantes morrem pelo motivo certo?
Sim. A perna de mutação desta spec está verde no CI deste commit. O motivo foi visto por leitura; não refiz a mutação aqui.

| Guarda | Por que o teste cai |
|---|---|
| arquivo novo no projeto | o comando sai com 0 e o nome sobra na comparação |
| arquivo novo no HOME | o mesmo, com o nome fora da pasta do projeto |
| conferência do arquivo de versão removida | o comando deixa de sair com 2, e o teste exige o código, a mensagem e nada criado |

### O corpo do PR confere com o diff?
Sim: arquivos, dois testes, três mutantes e "`bin/` não muda" batem. Diz os limites de projeto antigo, `--forcar` e suíte só no CI; faltam os do A1.

### O que rodei
- `python3 -m unittest` da classe nova e de `tests.test_ambiente_git.LeituraEstatica`: 13 testes, OK.
- `gh pr checks 1770`: tudo verde ou pulado por desenho; pendente só `bateria (espera parecer)`.
- Mutação e suíte inteira: só no CI.
