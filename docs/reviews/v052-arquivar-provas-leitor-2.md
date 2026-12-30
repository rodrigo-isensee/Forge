---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-leitor-2
commit: 21d83163ec98dc0d2b78cb0812ba09d5704d35f9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, leitores de prova fora do forge-check (E900.1235, PR 2024)

## Achados
- A1 (recomendado) tests/test_provas_arquivadas.py:49 · reproduzido: junto com o PR 2025 o texto não conflita, mas a varredura falha, porque `acrescenta_linha_de_portao` deixa de citar a pasta e sobra na lista. O segundo a entrar tira esse nome da lista; com isso a varredura passa.

## Sondas

## Parecer
**Aprovado para a `develop`.** Os cinco leitores passam pelo leitor único e, sem parte arquivada, respondem como antes. Nenhuma versão sai sem o corte 2 (PR 2025), como o corpo do PR declara.

afrouxamento real: sim, provisório, até o corte 2 entrar. O hook `agentes` passa a encerrar o agente pela entrega conferida que está na parte, e `voltas`, `metricas` e o placar passam a contar com ela, mas a guarda ainda não protege a parte contra edição à mão. O corpo e o título do PR dizem isso.

- ci: 21d83163ec98dc0d2b78cb0812ba09d5704d35f9 verde

### Os cinco leitores
| Leitor | Por onde lê | Parte que falta ou foi trocada |
|---|---|---|
| `hooks/agentes.py` | `ler_pedido`, com `expandir` | mantém o agente ativo, com uma linha no `erros.log` |
| `bin/forge_voltas.py` | as duas leituras do pedido, com `expandir` e `expandir_com_aviso` | aviso e `nao-medido` |
| `bin/forge_governanca.py` | `calcular`, com `expandir` | pedido fora da conta, com aviso |
| `bin/forge-placar` | `ler_pedido`, a única leitura do pedido | para, com o motivo |
| `bin/forge-fechar` | o módulo como script, só se igual ao da `develop` conferida | para antes de abrir ou buscar |

- **Leitura antiga:** a busca pela pasta dos pedidos em `bin/`, `hooks/` e `scripts/` não achou outro leitor de prova. Conferi no código as exceções do `forge-status`, do `forge-vigia`, do `hooks/meta.py` e do `forge_erros.py`: não leem prova, ou já leem a pasta das partes.
- **Outro uso no hook:** `objetos_de_fora` também chama o `ler_pedido`, para um arquivo do git. Se a leitura falhar, quem chama já recusa a cópia: falha fechada.

### Sem parte arquivada, base contra head
Cópia de 627 pedidos, nenhum com linha de referência; saídas iguais, comparadas por sha256.

| Leitura | Resultado |
|---|---|
| Placar (`historicos`) | igual |
| `metricas` (os 40 últimos por nome) | igual |
| Hook (`ler_pedido`) | igual |

Não repeti a comparação de `voltas` nem a do modo script em registros reais: valem a do autor, no PR, e os testes. No código, sem a referência, `expandir` devolve o próprio texto.

### O cenário mudado fora do brief
Em `tests/test_fechar_diz_o_que_houve.py`, o diff é uma linha de preparação: a cópia avulsa do `forge-fechar` leva também o leitor. A asserção é a mesma. A mudança é necessária, porque sem o leitor o fechamento agora para, e o cenário simula só a falta do `forge-check`.

### Junção
| Com | Conflito de texto (`git merge-tree`) | Varredura na árvore junta |
|---|---|---|
| `develop` em 8a868fa30419639c5442d002aaf29ddb0b61013c | não | verde |
| PR 2025 em 28356220a2bf23dcee42c3b5f3393a92ebbe571e | não | 1 falha (A1); verde sem o nome |

O A1 não bloqueia: este PR entra verde sozinho. O acerto é de uma linha, em quem entrar depois.

### Testes
- Os quatro grupos novos de `tests/test_provas_arquivadas.py` (10 testes): verdes aqui.
- `tests/test_fechar_diz_o_que_houve.py`: a classe do cenário mudado (4 testes) passou. O arquivo inteiro não terminou em 165 s, com a máquina carregada; o resto dele vale pelo CI.
- A suíte e a mutação são as do CI. Pendentes no PR só os checks que esperam parecer ou rótulo.
