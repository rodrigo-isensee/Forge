---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-forge-check-folga
commit: af2fdefccee0c78d0799bc72f10f8502a65a94f8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a leitura de custo da transcrição sai do forge-check (E900.1279, PR 2029)

## Achados
- A1 (recomendado) bin/forge-check:7101 · o PR diz que só `transcricao custo` muda sem o módulo ao lado; o `movimento` que para ou conclui o cartão também o usa: numa cópia incompleta com transcrição na janela, sai com 2 antes de gravar (reproduzido). Basta corrigir o texto do PR.

## Parecer
**Aprovado.** É só movimento de código: nenhuma regra, mensagem ou ordem muda. Um achado recomendado, sobre o texto do PR.

afrouxamento real: não. O código movido só soma tokens e não decide veredito; nenhum teste, invariante ou item da catraca sai. A catraca pede o rótulo porque o PR toca arquivo de controle.

- ci: af2fdefccee0c78d0799bc72f10f8502a65a94f8 verde

Run 52834286234: as 10 partes da suíte, a instalação e a mutação das duas specs verdes; run 52834286251: a conferência da catraca verde. Os checks pendentes esperam os pareceres e o rótulo.

### Só movimento?
Sim, comparado com a base 8a868fa30419639c5442d002aaf29ddb0b61013c:

- O corpo de `marcar_modelo` e o de `ler_objeto` (antes `_ler_objeto`) são iguais aos da base, linha a linha. `ler_objeto` ganha só uma docstring e dois parâmetros no fim, `ISO8601` e `marcar_agente`, que recebem os mesmos objetos do script.
- No `bin/forge-check`, saem essas duas funções e só `ler_uso` muda: carrega o módulo, passa os dois parâmetros e cita o módulo na docstring. Não sobra referência aos nomes antigos.
- Condições, pelo contador do `forge-mutante`: 4995 na base, 4966 no head e 29 no módulo. O teto é 5000.

### O módulo está nas listas?
- Índice: `docs/indice-forge.md` tem a linha dele.
- Catraca: o prefixo `bin/forge_check_` de `PROTEGIDOS` já o cobre.
- Testes afetados: a regra geral `bin/forge_*.py` do `forge-testes` o alcança, como aos outros dois `forge_check_*`, que também não têm linha própria no mapa. Lido no código; o `--listar` não rodou, por fila na máquina.
- Instalação: nenhuma lista de `bin/forge-init`, `bin/forge-atualizar`, `scripts/` ou `hooks/` cita os módulos irmãos pelo nome, e a instalação do CI está verde.
- Selo do resultado: o `forge-fechar` compara só o blob do `bin/forge-check`. O módulo fica fora, como os irmãos, mas só `ler_uso` o carrega, e os dois chamadores dela tratam de custo. O PR já aponta o E900.952 para cobri-los.

### O que foi conferido aqui
- `tests/test_forge_check_transcript.py`: 11 testes verdes.
- `custo_do_movimento` com o módulo: `custo total: 7 tokens`. Sem ele: a linha que diz o que falta e saída 2.
- A suíte e a mutação são as do CI; não rodaram aqui.
