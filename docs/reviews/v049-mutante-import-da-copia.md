---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-import-da-copia
commit: 3b0983b3bb2c070d9910f174700bd6355cf72f95
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, o teste do forge-mutante importa o módulo da cópia mutada (PR 1899, E1.4254)

- ci: 3b0983b3bb2c070d9910f174700bd6355cf72f95 verde

## Parecer
**Aprovado**, sem achados. O executor do `bin/forge-mutante` tira a própria pasta do `sys.path` antes de carregar os testes. O módulo de `bin/` importado por nome passa a vir da cópia mutada ou o import falha, e o controle sai vermelho.

afrouxamento real: não. A mudança só retira do caminho uma fonte errada: o "sobreviveu" falso some, e o teste que dependia do original passa a dar "controle vermelho" (saída 2), nunca "morreu" sem prova. Nenhum teste, limiar ou recusa sai, e a lista de `tests/test_testes_tocados.py` ganha um nome.

### O que o próprio executor usa
Continua carregado, por leitura do código:

- `forge_apoio_testes.py` e `forge_semaforo.py` são carregados pelo caminho do arquivo no topo do script, antes do `executar`, e os dois só importam a biblioteca padrão.
- Eles não ficam em `sys.modules`. O teste que os importa por nome recebe os da cópia.
- Os imports tardios de `hooks/` estão no pedido da vez, que roda no processo principal e não no `--executar`.

### A linha a mais em `tests/test_testes_tocados.py`
É necessária. O módulo novo declara `bin/forge-mutante` em `COBRE`, entra no plano dirigido, e o teste compara o plano por lista exata. Nenhum nome sai.

### Junção com o PR 1896
Sem conflito: `git merge-tree` da develop em 8ba91a49d com o head sai com rc=0. O arquivo resultante traz os dois nomes do PR 1896 e o deste. Na árvore da junção, o `forge-testes --listar bin/forge-mutante` aponta os três. O teste em si não foi rodado nessa árvore; isso fica para o CI da integração.

### Specs antigas
Não encontrei spec que mude de veredito. A conferência foi estática, sem rodar as specs antigas:

- Todo `tests/*.py` que importa por nome um dos 32 módulos de `bin/` põe a pasta `bin/` da própria árvore no caminho antes do import, no topo do módulo ou na função.
- Os scripts de `bin/` e os hooks que importam um módulo irmão inserem a pasta ao lado deles. Os quatro casos sem inserção própria no import (`forge_dora.py`, `forge_pronto.py`, `forge_sempre_atual.py` e a contagem de pendentes do `forge-status`) só são alcançados por quem já a inseriu.
- `forge-mutante --conferir --todas` dá a mesma saída na base e no head: só ids repetidos que já existiam, nenhum trecho fora do lugar.

Limite: import montado em tempo de execução com nome variável só foi procurado por busca de texto. Se algum escapou, o sintoma é "controle vermelho" à vista, o critério de reversão do PR.

### Provas
- `tests/test_mutante_import_da_copia.py`: 3 testes, verdes nesta cópia. Cobrem o import da cópia, a pasta original que chega por link no `PYTHONPATH` e a falha à vista.
- `forge-mutante --cobertura` contra a base: rc=0, a única condição mudada (`bin/forge-mutante:309`) está coberta pela spec do pedido. O job `mutação (specs do diff)` está verde no CI; não li o log dele.
- Suíte: a do CI, nas 10 partes. Não a rodei de novo.
- Tamanho: 5 linhas novas de código, um comportamento.
