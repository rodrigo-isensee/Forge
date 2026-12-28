---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-promocao-prova-da-rodada
commit: 4411676525d039ea7e730ebfee51d5e895672b5d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, PR 1889 (revalidação depois da volta), E1.4230

## Parecer
Aprovado, sem achado novo. Instância diferente da autora. Delta lido: `7171db7a..44116765`, pelo `forge-check parecer delta` (`bin/forge-fechar`, o fragmento, a spec de mutantes e o módulo de teste); o que já estava aprovado não foi rejulgado.

**Ordem do filtro.** O exigido passa a ser filtrado pelas rodadas provadas do PR e só depois perde a execução superada, dentro do que sobrou. Nenhum check-run de fora entra mais nessa conta, então nenhum verde de fora esconde o vermelho ou o cancelado exigido do PR. O descarte (`sem_superada`) é o mesmo `awk` de antes, movido para uma função.

Sonda: 1500 conjuntos sorteados de execuções de um mesmo check (suíte do PR e de fora, com e sem o push cancelado), a ordem velha contra a nova, com a função real do script. A nova nunca aprovou o que a velha recusava (0 casos) e parou 10 que a velha aprovava.

**Efeito no passo 6.** É a mesma função, e o passo 6 também fica mais estrito. O caso legítimo segue: cancelado do PR superado por um verde ou pulado mais novo do próprio PR mescla, com teste. Os check-runs não obrigatórios seguem lidos de todas as rodadas, como antes, e o PR declara esse limite.

**Mensagens.** Cada parada sobre a rodada diz a causa e o próximo passo, e conferi os passos contra o código:
- PR fechado: manda reabrir antes de repetir. Certo, porque o passo 3 e o P5 só reusam PR aberto e abririam outro no mesmo commit.
- Head trocado: apagar o ramo e repetir é o que o P4 já pede para ramo em outro commit.
- Leitura do PR que falha: tem parada própria e não afirma mais que o PR mudou.
- `proximo_do_pr` relê o estado em subshell e não altera as variáveis de quem chama.

**Desvio do autor (dois PRs no mesmo commit): correto.** A lista de PRs é lida com `state=all` e compara o sha do head, então o PR fechado também conta; repetir, fechar ou reabrir não muda o resultado. Pedir outro commit é a única saída que o código aceita, e bate com a sonda do parecer anterior. Mandar reabrir seria instrução falsa. O P5 ainda abrir o segundo PR sozinho fica fora deste PR, que o declara.

**Specs.** As quatro guardas novas (ordem do filtro, releitura que falha, PR fechado, descarte dentro do próprio PR) têm mutante e teste de comportamento, com o merge ou a parada conferidos.

afrouxamento real: não. O conjunto de execuções exigidas julgadas só pode crescer, e só com execuções que não são verdes; nenhuma parada saiu, e a releitura que falha continua parando antes do merge.

Testes: as classes `PromocaoCheckDeOutraRodada` e `FecharCheckDeOutraRodada` de `tests/test_fechar_checks_do_head.py`, 30 testes, OK. A suíte e a mutação das duas specs são as do CI; não as rodei aqui.

CI do head lido em `gh pr checks 1889`: suíte 1/10 a 10/10, instalação, verificações longas, passos, mutação e catraca verdes; os ignorados são jobs de push na develop e a cobertura informativa. Pendente, só a espera do parecer.

Não verificado: nenhuma promoção real rodou com este código; o filtro foi medido no `gh` falso.

- ci: 4411676525d039ea7e730ebfee51d5e895672b5d verde
