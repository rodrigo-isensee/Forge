---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ferramentas-git-neutro
commit: 0ac491db9e78d9b23f4d99779743ec1927a6453e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (as ferramentas de teste leem o git pelo caminho protegido, PR 1737)

Etapa E1.3932, sobre a entrega das E1.3700, E1.3733 e E1.3923. Lido o diff inteiro contra a base f0b87856069fbf765be7f24a9dd11b2c6e94dcf1: os cinco arquivos de `bin/`, os testes, as listas de mutantes e o fragmento do changelog.

## Achados
- A1 (recomendado) bin/forge-testes:1492 · O resumo do `--regerar` ignora o código de saída do git: se o diff falha, não sai nada e nenhum aviso. Antes o texto de erro do git aparecia na tela. Visto na leitura. O veredito do comando não muda; basta avisar.

## Parecer
Aprovado, com um recomendado que não devolve a entrega.

### Os dois pontos do conflito ficaram com todas as partes?
Sim. Refiz a junção e comparei com o que foi gravado. Os dois pontos são de `bin/forge-testes`:
- lista `FORGE_CHECK`: ficaram as duas entradas da develop (`test_k164_mesma_base` e `test_anotar_historico_sem_decisao`) e a linha dos cinco módulos desta entrega;
- regra de `bin/forge_erros.py` no mapa: ficaram `test_teto_do_registro`, da develop, e `test_ferramentas_git_neutro`, desta entrega.

A segunda junção com a develop não teve conflito.

### O valor esperado trocado no teste é legítimo?
Sim, nos dois casos:
- `tests/test_afetados_catraca_custo.py`: a lista esperada de `bin/forge-testes` ganha `test_ferramentas_git_neutro`, que o mapa passou a citar. Nada saiu da lista. O mesmo vale para as duas listas de `tests/test_testes_tocados.py`.
- `test_fila31_f2_resolver_da_o_sha_ou_none`: antes o repositório vinha da variável herdada; agora o teste entra na pasta e põe na variável um caminho que não existe. É a mudança pedida (a leitura não herda essas variáveis), e o teste ficou mais exigente.

### Cada conserto do último commit prova a guarda pelo motivo certo?
Sim. Apliquei as trocas numa cópia temporária e li a falha de cada uma:
- **Condição parecida de outro hunk** (`bin/forge-mutante:915`): o teste novo cai porque a condição apagada some da saída e o código vira 0, que é o que a guarda impede. O teste anterior passa com a troca aplicada, então a substituição era necessária.
- **Vírgula na troca do diff de submódulo** (`bin/forge_apoio_testes.py:150`): com a tupla mantida, o teste cai porque a troca de commit do submódulo deixa de aparecer como hunk, não por argumento quebrado.
- **Data nova a cada chamada** (config relida, `bin/forge_apoio_testes.py`, `git_lido`): seis rodadas com a troca aplicada, seis falhas, todas pela marca da isca.
- **Lista de afetados**: tratada acima.

### Guardas do diff
- Shell: o diff não toca nenhum arquivo nem linha de shell do produto. Não há guarda em shell sem mutante. O shell que existe é o corpo da isca, dentro do teste.
- Python: `forge-mutante --cobertura` contra a base dá todas as condições novas cobertas e duas isentas. Conferi as duas isenções: as guardas mudaram de lugar, e os mutantes citados nelas caem no lugar novo (aviso da busca que falha e variáveis herdadas).
- As quatro isenções retiradas de `tests/mutantes/v0454-f2.json` não são mais necessárias. Nenhum mutante antigo saiu; os editados seguem com a mesma guarda.

### Há afrouxamento real?
afrouxamento real: não. Nenhuma recusa, limite ou teste saiu, e sem o caminho protegido as duas ferramentas param com erro. Uma leitura fica mais estreita, declarada no PR: mudança não commitada dentro de submódulo não conta mais como árvore mudada. Ela vira aviso, e a troca de commit do submódulo segue contando. É o mesmo critério já usado em `bin/forge-adotar`, `bin/forge_versoes.py` e `hooks/vigia.py`; o Forge não tem submódulo.

### Código e testes
- Um comportamento, com 99 linhas acrescentadas em `bin/`, dentro do teto por item. Uma função só (`git_lido`) para as ferramentas de teste, sem cópia da lista de proteção.
- Rodados aqui, no head: `tests.test_ferramentas_git_neutro`, o teste novo de `tests/test_forge_mutante.py`, `LimiteLocal` e `GitDaCopia`: 27 testes, OK.
- O teste prova a isca com o git comum antes de cada caso, então a ausência da marca vale.

- ci: 0ac491db9e78d9b23f4d99779743ec1927a6453e verde
Run 51622464430: suíte 1 a 10, instalação, verificações longas e as onze listas de mutação do diff. Pendente só a espera deste parecer.
