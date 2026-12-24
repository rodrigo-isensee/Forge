---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-git-neutro
commit: fdac7917aed45387d55d1a25d7abb6935d79d00b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (PR 1724, uma leitura só confere mudanças não salvas)

Etapa E1.3896. Diff lido: `66bf0d274...fdac7917a`. O revisor não é o autor.

## Achados
- A1 (recomendado) bin/forge-upgrade:167 · com filtro definido na config do projeto, arquivo já salvo pode sair como alterado, e a mensagem manda commitar, o que não resolve. Reproduzido: git comum vazio, `estado` dá ` M`. O risco está no PR; falta a mensagem dizer a causa.
- A2 (recomendado) bin/forge_versoes.py:591 · em `restaurar_projeto`, `_comando_neutro` roda sem tratar `EstadoIlegivel`: se o git falhar entre as duas leituras, sai erro cru no lugar do aviso. Reproduzido com falha simulada.
- A3 (recomendado) bin/forge_versoes.py:541 · a docstring promete a coluna do `git status`, mas submódulo recém-posto no índice e sujo sai `A ` em vez de `AM`. Reproduzido. Nenhum uso atual depende dessa coluna; basta ajustar o texto.

## Sondas

## Parecer
Aprovado, sem bloqueante.

**afrouxamento real: não.** Nos usos que o diff toca, a conferência ficou igual ou mais exigente: falha do git na restauração deixa de passar por "nada mudou" e vira aviso, sem tocar em arquivo; o `forge-upgrade` passa a ver arquivo novo mesmo com a config que o esconde. As três isenções de mutante são de guardas que mudaram de lugar, cada uma com o mutante no lugar novo.

### Perguntas do brief
- **Mesma leitura?** Sim, nos usos que este PR cobre: `mudancas_nao_salvas` do `forge atualizar`, `mudou` do `forge-upgrade` e `arquivos_alterados`, da restauração depois da troca do plugin, chamam `forge_versoes.estado`. Os dois primeiros contam os arquivos novos; a restauração os deixa de fora de propósito, porque só devolve arquivo versionado. A resposta vale para esses usos, não para outros comandos.
- **O texto promete só o que o código faz?** Sim no changelog e na descrição do PR, que citam só o `forge atualizar` e o `forge-upgrade`. A ressalva é a docstring do A3.

### Conferências
- Sonda própria contra o git comum: filtro do projeto, submódulo no índice limpo e sujo, renomeado, subpasta e repositório sem commit. Mesmos nomes, salvo o caso do A1; coluna diferente só no A3.
- `mudou(fora=" ?")` olha só o índice, que é o que entra no commit do `forge-upgrade`.
- O mapa do `bin/forge-testes` acompanha a dependência nova do `forge-upgrade`.
- Tamanho em `bin/`: 119 adições e 31 remoções, 150 linhas, no teto.
- Rodados aqui: `tests.test_atualizar_git_neutro` e `tests.test_atualizar_tropecos.NaoSalvas`, 29 testes, OK. Suíte e mutação: só no CI.

- ci: fdac7917aed45387d55d1a25d7abb6935d79d00b verde

Run 51593965497, concluído com sucesso.
