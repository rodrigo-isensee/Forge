---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-upgrade-mostra-saida
commit: 57398130d1b354f65d6503f3ff4730cecb3b37ba
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049, `forge-upgrade` mostra a saída da migração que deu certo (PR 1690)

## Achados
- A1 (recomendado) bin/forge-upgrade:202 · a saída sai sem dizer de qual migração é: com dois passos sem mudança de arquivo não há linha `commit`, e os avisos de 9.9.0 e 9.9.0 (b) saíram colados (reproduzido). Sugestão: imprimir o rótulo antes das linhas, só quando houver texto.
- A2 (recomendado) bin/forge-upgrade:135 · a tabulação vira `?` (reproduzido: `B?com tab`), embora não engane o terminal nem o leitor. Sugestão: trocar a tabulação por espaço antes do filtro.

## Parecer
Aprovado, sem bloqueante. São 9 linhas de código e um comportamento só, o que a etapa pede.

**Afrouxamento real: não.** Nenhuma regra, trava ou teste sai. A migração que falha para no mesmo ponto, com a saída dela e sem gravar a versão.

**Quem lê a saída do `forge-upgrade` muda de comportamento? Não.**
- `bin/forge-atualizar:491` (simulação): a migração não roda com `--simular`, então a saída é a mesma.
- `bin/forge-atualizar:522` (sucesso): procura a primeira linha que começa com `gh pr create`. A marca `  | ` impede que a linha da migração seja escolhida, inclusive depois de U+2028, porque o `splitlines` do upgrade corta nos mesmos pontos que o do leitor.
- `bin/forge-atualizar:512` (falha): mostra a saída inteira, agora também com as linhas das migrações anteriores que deram certo. Só acrescenta contexto, e o motivo continua no fim.
- `bin/forge_sempre_atual.py:891`: decide pelo código de saída. O texto só entra no resumo de 160 caracteres da falha; com uma migração boa antes da que falha, o resumo segue abrindo com o motivo (executado, também com 600 linhas de aviso antes).
- CI e `scripts/`: nenhuma chamada que leia essa saída (busca por `forge-upgrade` em `.github` e `scripts`).

**Ordem de `stdout` e `stderr`: entende-se, com a ressalva do A1.** De cada migração sai primeiro todo o `stdout` e depois todo o `stderr`, sem colar um no outro. A intercalação original se perde, como já se perdia na mensagem de falha. As migrações saem na ordem em que rodam. Quando uma falha e os dois canais vão para o mesmo arquivo, o motivo aparece antes das linhas das que deram certo; vem do buffer do `stdout`, já era assim na base com as linhas do próprio upgrade.

**Limite declarado pelo autor:** pelo `forge atualizar` e pela abertura automática, no sucesso, o aviso ainda não chega à pessoa. Confirmei nos dois arquivos. Está fora dos arquivos da etapa e o PR o declara; precisa de cartão próprio.

**Provas:** os 6 testes de `tests.test_atualizar.SaidaDaMigracao` passaram nesta cópia. No CI do head, os 5 mutantes de `tests/mutantes/v049-upgrade-mostra-saida.json` morreram; eles cobrem a chamada e as guardas de `mostrar_saida`. A suíte inteira foi lida do CI, não rodada aqui.

- ci: 57398130d1b354f65d6503f3ff4730cecb3b37ba verde
