---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-p3-intermitente
commit: 489fccae63fc622225f1864d7327472bfc0271ab
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (E1.2293, PR 1506, teste do prazo do P3)

Diff testado: `tests/test_fechar_p3_sem_execucao.py` (prazo de `--espera-ci` 4 para 6, limite `dt >= 4` para `dt >= 5`) e o fragmento de changelog. O `bin/forge-fechar` não muda, então não há guarda nova nem mudada e não há spec de mutante a declarar. Rodei só o teste afetado, `test_marca_no_topo_sem_execucao_espera_o_prazo_como_antes`; a suíte inteira é do CI.

- ci: 489fccae63fc622225f1864d7327472bfc0271ab verde

O run do `489fccae` terminou em sucesso (run 49464232319). O head atual `c7140ca5` só soma os pareceres de review e de segurança (diff em docs/reviews/ e docs/security/), e o `gh pr checks 1506` dele está verde, com as 10 partes da suíte, instalação e mutação. Fica pendente só `bateria (espera parecer)`, que espera este parecer.

## Critério → teste → resultado
Pedido de correção sem especificação nova: não há `CA-n`. As obrigações vêm do cartão E1.2285 e do brief.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A queda existia antes | teste da base 80ee33d4, 20 rodadas | piso do prazo inteiro (4 s com resolução de 1 s) | reproduzida: 3 de 20 caíram |
| Teste novo estável | teste do head, 30 rodadas | `dt >= 5` com prazo 6 | 30 de 30 passaram |
| Carência mutada reprova | mutante de `bin/forge-fechar:1634` e mutante de `:1629` | carência (2 s) contra o limite de 5 s | os dois morreram |

## Cenários e resultado real
Comando de cada rodada, na raiz da cópia de revisão: `python3 -m unittest tests.<módulo>.P3SemExecucao.test_marca_no_topo_sem_execucao_espera_o_prazo_como_antes`.

1. Antes da mudança (a base `80ee33d4`, o teste copiado para `tests/` e apagado depois): 20 rodadas, 17 verdes e 3 vermelhas. As falhas: `3.4266 not greater than or equal to 4`, `3.6730 not ...` e `3.7563 not ...`. O mínimo foi 3,427 s. A taxa de 3 em 20 é mais alta que a de 1 em 20 do brief (mínimo 3,688), mas é a mesma queda e o mesmo mecanismo: o `$SECONDS` tem resolução de 1 s e o piso real do prazo 4 é pouco mais de 3 s.
2. Teste do head: 30 rodadas seguidas, nenhuma falha (30 de 30). Cada rodada leva uns 6,7 s.
3. Mutante M1, `bin/forge-fechar:1634`, tira `&& [ "$4" != "$2" ]` (a carência passa a valer também com a marca no topo). Com o controle verde na mesma cópia, o teste reprovou em 3 de 3 rodadas, por `0 != 1` (o P3 segue com aviso e o código de saída vira 0). O módulo inteiro dá 1 falha em 4 testes, só neste.
4. Mutante M2, `bin/forge-fechar:1629`, troca `prazo=$3` por `prazo=$((intervalo * 2))` no `local` (o prazo inteiro vira a carência e o código de saída continua 1). O teste reprovou em 3 de 3 rodadas, só pelo `dt`: 2,451, 2,534 e 2,496 s contra o limite de 5. A folga entre a carência e o limite é de uns 2,5 s.

Vermelho antes do verde: a mudança não adiciona teste, só afina um existente cuja falha é de tempo e não determinística. O equivalente deste parecer é a rodada 1 (a base cai em 3 de 20) mais as rodadas 3 e 4 (o teste do head cai sob mutante). Não rodei `forge-testes --vermelho`, que daria só o veredito de uma rodada.

Janela de carga (cgroup, `cpu.stat`, sem `cpu.pressure` nesta máquina), do início ao fim das rodadas: `usage_usec` 181774015309 para 183242253316; `nr_throttled` 276676 para 279368 (2692 períodos limitados); `throttled_usec` 30475117000 para 30572638462 (97,5 s de limitação em cerca de 24 min, 4 CPUs). A carga era moderada e a máquina limitou o cgroup durante as rodadas, e o teste do head passou assim mesmo: o piso estrito do prazo inteiro vale com carga porque a espera só aumenta.

## Observações
- O teste cobre só um lado do ruído (relógio rápido demais). A carência de 2 s tem folga de uns 2 s até o limite; runner muito lento alonga a carência e a aproxima do 5, mas o mutante só passaria se a espera passasse de 5 s e, nesse caso, a regra errada (prazo inteiro) é indistinguível pelo tempo. Risco aceito e já tratado no review.
