---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-volta-delta-rapidos
commit: db2c5ac18dd72c3c10cc8ce3ab10c04af9993f86
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: testes da volta por delta num fork (PR 2088, E900.1711 e E900.1772)

Aprovado na rodada 2. O bloqueante da rodada 1 está resolvido no código, sem rótulo, e o delta não abre caminho de ataque.

- ci: db2c5ac18dd72c3c10cc8ce3ab10c04af9993f86 verde

## Gatilhos
Gatilhos: nenhum da lista; parecer exigido pela classe C (apoio dos testes).

## Achados
- A3 (recomendado) tests/apoio_forge_check_fork.py:34 · não explorável: `_PROPRIAS` é o caminho real; módulo carregado por um caminho com link não casa e passa ao filho (sonda: 4 passaram; pelo caminho real, nenhum). A suíte do CI não carrega assim. Correção: comparar com o caminho resolvido. Vira cartão.

## Sondas

## Rodada 2: revalidação por delta (E900.1772)
Delta lido: `b1283171379e0b7ff0d1dafbbfac9002d5d59107..db2c5ac18dd72c3c10cc8ce3ab10c04af9993f86`, 3 commits e 5 arquivos, só em `tests/` e `docs/engineering/`.

**Achados da rodada 1**
- A1 (era bloqueante): resolvido. O caso `volta` voltou à lista `casos` (tests/test_suite_partes.py:1321), com a asserção do fork no laço. A catraca contra a base aafe24463cf1cbf709e2c2bc8fccab8087c896c6 deu rc 0 na cópia, e os checks `catraca` e `catraca (conferência)` passam no head, sem rótulo.
- A2 (era recomendado): resolvido. `_PROPRIAS` cobre o repositório inteiro (tests/apoio_forge_check_fork.py:22) e o `sys.path` do filho é refeito sem as entradas do pai (linha 71).

**O que o filho deixa de herdar**
- Módulos e `sys.path`: com `test_volta_por_delta` e `test_suite_partes` carregados no pai (23 módulos do repositório) e o valor real de `_PROPRIAS`, um script de sonda teve no filho a mesma saída de um processo novo: nenhum módulo do repositório, nem pelo nome, e o mesmo `sys.path`. O limite é o A3.
- `atexit` e `weakref.finalize`: o filho esvazia os dois registros antes de qualquer outra ação (linhas 57 a 59), então a limpeza do pai não roda nele nem apaga pasta do pai.
- Segue herdada, e está dita no docstring, a troca que o pai faça na biblioteca padrão.

**Limpeza do filho**
- Na saída roda só o que o script registrou (linha 85), e o `os._exit` fica num `finally` próprio (linha 89): falha na limpeza não devolve o filho à suíte nem muda o código de saída.
- A remoção de pasta que isso passa a executar é a do próprio script (bin/forge_git.py:253), sobre a pasta temporária que ele criou, como no processo novo.
- O `_clear`, o `_run_exitfuncs` e o registro do `finalize` são internos da biblioteca padrão. Por leitura, se um deles mudar, os testes novos do apoio acusam: eles exigem a limpeza do script e a ausência da do pai.

**Algum teste ficou mais fraco?** Não. Afrouxamento real: nenhum.
- O caso `volta` exige uma chamada ao fork e nenhuma ao lançador de processo; os outros casos mantêm a asserção de antes.
- O teste novo de herança compara saída e erro inteiros com os de um processo novo e exige código 0. Rodei os 7 testes do apoio e da classe da lista: verdes.
- Limite já apontado pelo QA na rodada 2: nenhum teste guarda o valor real de `_PROPRIAS`. Concordo; o cartão do A3 pode cobrir os dois.

**Mutação:** o veredito se apoia nela para a cobertura mantida, e ela já terminou. A rodada 53238992123 (PR 2095) concluiu com sucesso nas 21 specs antigas; o head dela é o deste PR mais uma linha em cada spec, conferido na comparação dos dois commits. A conta de 132 mutantes, todos mortos, é do `tech-lead`; conferi a conclusão dos jobs, não mutante por mutante.

**CI do head:** as 10 partes da suíte, a instalação, a mutação do diff e a catraca verdes. Pendentes só os dois status que esperam os pareceres.

## Rodada 1 (E900.1711), no commit b1283171379e0b7ff0d1dafbbfac9002d5d59107: reprovado
O apoio novo não abre caminho de ataque. Reprova por um motivo só: a catraca está vermelha no head por item tirado de lista de teste (rc 1, não a espera de rótulo, rc 3), e isso se corrige no código, sem rótulo.

**Achados e sonda da rodada 1**
- A1, bloqueante, tests/test_suite_partes.py:1320: o caso `volta` saiu da lista `casos` e a catraca (R-CONFORMIDADE) fica vermelha no head. Correção: devolver `volta` à lista, com a asserção do fork dentro do laço (ensaiado: catraca rc 0, sem rótulo).
- A2, recomendado, tests/apoio_forge_check_fork.py:17: o filho herda de `tests/` os módulos já carregados e as entradas do `sys.path`: importação que falharia no programa real passaria no teste. Correção: incluir `tests/` em `_PROPRIAS` e tirar do `sys.path` do filho o que é do repositório (linha 57).
- S1, `tests/catraca.py --base aafe24463cf1cbf709e2c2bc8fccab8087c896c6`: esperava rc 0, ou rc 3 se só falta rótulo; obteve rc 1, o item `volta` saiu da lista que alimenta teste em tests/test_suite_partes.py.

**Detalhe do A1.** Severidade baixa; esforço P; dono: o autor da E900.1697. Mesmo resultado no CI (`catraca (conferência)`) e na cópia. Não há controle de segurança mais fraco: o caso confere qual lançador o auxiliar usa, e o teste novo ainda exige uma chamada ao fork. Bloqueia porque o check é controle do Forge e não se contorna. Ensaio em clone descartável: `volta` de volta em `casos`, `subprocess.run` e `rodar_forge_check` trocados no mesmo laço e uma asserção para os dois; a catraca deu rc 0 e a classe do teste passou.

**Detalhe do A2.** Severidade informativa; esforço P; dono: o autor da E900.1697. Sem caminho de ataque: é fidelidade do teste. Sonda com script de brinquedo: no processo novo, nenhum módulo de `tests/`; no fork, 19, entre eles `catraca` e `neutralidade`, e a pasta `tests/` no `sys.path`. Hoje não mascara nada: o forge-check carrega esses dois pelo caminho do arquivo, com outro nome, e a comparação abaixo não achou diferença. A correção proposta foi ensaiada com A1: 19 testes do apoio, da lista e de três classes do módulo, verdes. Troca feita pelo pai na biblioteca padrão (`mock.patch`) também chega ao filho; nas trocas lidas nos módulos que usam a classe `Repositorio`, não achei chamada ao `check` dentro delas. Vale uma linha no docstring.

**O que foi conferido**
- **Só em teste:** nada em `bin/`, `hooks/`, `scripts/`, `.github/`, `.githooks/`, `agents/`, `skills/` ou `templates/` cita o apoio; só dois módulos de `tests/` o importam.
- **Escrita:** saídas em arquivo temporário sem nome (linha 81). O bytecode do script vai para `bin/__pycache__/`, ignorado pelo git, como no lançador antigo.
- **Ambiente:** o filho limpa o ambiente e recebe só o `env` dado (linha 51). Com variável falsa no pai e fora do `env`, nem o filho nem o processo neto a viram. Ela segue em `/proc/self/environ`, que guarda o ambiente inicial do pai; a busca em `bin/` e `hooks/` não achou leitura desse arquivo, e o filho roda com o mesmo usuário do pai.
- **Estado do pai:** módulos de `bin/` e `hooks/` saem antes da carga (linha 55); `HOME` e a pasta temporária são relidos; o filho sempre termina em `os._exit` (linha 74), sem voltar à suíte, e morte por sinal dá código negativo.
- **Verde falso:** cada chamada de `test_volta_por_delta` rodada nos dois modos, comparando código, saída e erro: 264 de 265 iguais. A diferente é efeito da sonda: o `parecer delta` atualiza a base na primeira execução, e a segunda já a acha atualizada.
- **Afrouxamento real:** nenhum controle de segurança mais fraco no diff. A mutação é do QA.
- **CI do head:** as 10 partes da suíte e a instalação verdes; vermelhos só `catraca` e `catraca (conferência)` (A1); `bateria (espera parecer)` pendente.

## Detalhe dos achados
**A3.** Severidade informativa; esforço P; dono: o autor da E900.1697. Sem caminho de ataque: é fidelidade do teste, e só quem já roda a suíte na própria máquina cai nele. A carga pelo `unittest` a partir da pasta corrente usa o caminho real, então o CI e o envio local não são afetados. Correção mínima: resolver a origem do módulo antes de comparar (linha 34), com um teste que use o valor real de `_PROPRIAS`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática, sondas locais, os testes do item e a catraca. Ausentes do ambiente: gitleaks, osv-scanner, Semgrep e zizmor; o diff não tem dependência nem workflow, e a leitura dele não achou segredo.
