---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-rele-status
commit: c6c9927cb24e5ff0ad77868a5799291eb3451fee
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049, a cópia é relida depois da última consulta (PR 1833, E1.4111)

**Aprovado, sem achado novo.** O bloqueante da rodada anterior está corrigido. Em nenhum dos casos sondados saiu uma cópia que a develop segura.

- ci: c6c9927cb24e5ff0ad77868a5799291eb3451fee verde

Só a `bateria` está pendente, à espera dos pareceres.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por mudar a guarda de uma remoção de arquivos.

## O que foi lido
O delta de `3a0767bf233cae7d7fef5085ce78bf223189b538` até o head: `ler_nos_dois` em `bin/forge-copia`, um teste novo, um mutante novo e três realinhados.

## Achado anterior
- **A1, corrigido** (`bin/forge-copia:1185`). As duas leituras rodam sempre que a primeira não dá erro. O erro de qualquer uma segura, e sem erro vale a soma das duas saídas.
- O teste que faltava existe: o erro do índice só na primeira lista de commits, em clone e em worktree, no `limpar` e no `varrer`. O mutante que volta à leitura única morre no CI.

## Alguma cópia que a develop segura ainda sai?
**Não, em nada do que sondei.** Repositórios temporários; olhei se a pasta seguia no disco.

As profundidades da rodada anterior, com o mesmo dano (pai inválido no commit indicado). Cada linha vale para o `limpar` e o `varrer --apagar`:

| Commit com o dano | Tipo | develop | head anterior | este head |
|---|---|---|---|---|
| HEAD | clone e worktree | fica | fica | fica |
| HEAD~3 | worktree | fica | fica | fica |
| HEAD~5 e HEAD~9 | worktree | fica | **sai** | fica |
| HEAD~13 | clone e worktree | fica | fica | fica |
| HEAD~16 | clone e worktree | fica | **sai** | fica |
| HEAD~3, HEAD~5 e HEAD~9 | clone | sai | sai | sai |
| HEAD~20 | clone e worktree | sai | sai | sai |

Sem dano, a cópia terminada segue saindo nas duas versões.

Amostra sorteada, com os dois programas sobre a mesma cópia, restaurada entre um e outro. São onze tipos de dano no índice (campos do commit, bytes trocados, cabeçalho, arquivo cortado e identificador), com e sem rascunho de parecer já publicado:

| Comando | Casos | A develop segura | Desses, saem neste head |
|---|---|---|---|
| `limpar` e `varrer --apagar` | 544 | 178 | 0 |
| `varrer --enviadas --apagar` | 455 | 219 | 0 |

- Nos 999 casos a decisão foi a mesma nas duas versões. Desses, 168 têm o dano no HEAD ou no commit anterior, onde importa o `log -g`, lido só sem o índice.
- **Por leitura:** o `status`, a busca do PR e o `fsck` seguem com o índice ligado, como na develop; as listas de commits e o `merge-base` são lidos das duas formas.
- **Cópias reais, só com `--seco`:** as duas versões deram a mesma lista, 34 sairiam e 84 ficam. Nada foi apagado.

## Limites
- É amostra, não prova de todos os danos possíveis.
- O instante entre a última leitura e o apagar continua como na rodada anterior: vem de antes do PR, que o encurta e o declara. Não é achado.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum.
- **Não sondado:** o `--entregues`, que se recusa dentro do sandbox; não contornei a recusa.
- **Ferramentas:** leitura do diff, os 14 testes do módulo (verdes) e as sondas acima. Suíte e mutação só pelo CI. Nenhuma varredura de dependência ou segredo: o diff não traz nenhum dos dois.
