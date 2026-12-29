---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-mapa
commit: fd6c838c191a48775a1a46ef0bbfe66585552037
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, mapa do forge-testes (E900.811, PR 1963)

## Parecer
**Aprovado, sem achado.** O mapa passa a levar `bin/forge-mutante` e `bin/forge-changelog` aos três módulos que faltavam, e nenhum teste sai do plano de nenhum arquivo mapeado.

afrouxamento real: não. O diff só acrescenta módulos ao plano; nenhuma asserção, guarda, limite ou regra sai nem muda. O aviso da catraca é a lista exata do teste, que só cresceu.

- ci: fd6c838c191a48775a1a46ef0bbfe66585552037 verde

### Planos na base e no head
Comparados com script próprio, o `bin/forge-testes` de `452dacc90` contra o do head, os dois sobre a árvore do head.
- **Mapa:** 79 regras nos dois lados, na mesma ordem. Dos 4944 arquivos versionados que o mapa casa, só dois mudam de destino, os dois do PR; nenhum destino perde módulo. Fora do mapa o código é o mesmo, então os demais planos não mudam.
- **`bin/forge-mutante`:** entram `test_diario_mutantes_prazo` e `test_suite_partes` no plano dirigido e no corte local; no plano de afetados eles já estavam. Nada sai.
- **`bin/forge-changelog`:** entra `test_changelog_contagens` no dirigido, nos afetados e no corte local. Nada sai.
- **Vagas do corte local:** a conta de testes sobe 87 num arquivo e 5 no outro, como o PR declara. O total aqui foi 668 e 360, contra 633 e 325 no PR; não apurei a origem da diferença fixa de 35. Nos dois casos fica abaixo do limite de 1000 e nenhum módulo antigo perde a vaga.

### Os três nomes entram pelo motivo certo
- `test_diario_mutantes_prazo` confere a linha do workflow que chama o `forge-mutante` com prazo e roda o passo com um falso dele.
- `test_suite_partes` confere quais jobs do CI chamam o `forge-mutante` e roda o passo dos mutantes.
- `test_changelog_contagens` roda o `forge-changelog release` e confere as contagens impressas.

### Aviso da catraca
`python3 tests/catraca.py --base` contra a base sai com `rc=0` e um aviso só: valor esperado trocado em `test_arquivo_mapeado_renomeado_inclui_os_modulos_do_caminho_antigo`. A lista só ganhou `test_diario_mutantes_prazo` e `test_suite_partes`. No arquivo inteiro, nenhum nome de módulo sai, a contagem de cada tipo de asserção é a mesma e os métodos de teste seguem 263.

### Junção com os PRs 1954 e 1961
Ensaio com os heads remotos `61c0b6fd2` (1954, já com a `develop` em `2c76beee9`) e `9a2dba11d` (1961): os três pares e a soma dos três juntam sem conflito. Os dois mexem na lista do `bin/forge-copia`, linhas vizinhas das deste PR, não nas mesmas. Na árvore somada, as classes do mapa, o teste do arquivo renomeado e o `test_forge_testes_corte_barato` passam (55 testes, OK).

**Ordem de entrada: 1954, 1963, 1961.** O 1954 já tem pareceres e a `develop` atual; o 1961 ainda espera o CI. Não há dependência entre eles: se o 1954 atrasar, este pode entrar antes.

### Provas
- `gh pr checks 1963` no commit revisado: suíte nas 10 partes, `bateria (python 3.14)`, verificações longas, instalação, mutação da spec do diff e `catraca` verdes; pendente só o check que espera o parecer.
- Aqui: `tests.test_testes_tocados`, 256 testes, OK, 1 pulado (o sandbox não dá acesso ao `/proc` do processo); `tests.test_forge_testes_corte_barato`, 17 testes, OK.
- Mutação: vale o check do CI; não rodei localmente.

### Regras de leitura
Tamanho: 2 linhas de código trocadas, um comportamento. O teste novo confere o plano real, não o texto da fonte, e cada nome tem mutante declarado. Fragmento do changelog presente. ADRs e regras com ID: sem desvio. Segurança: parecer próprio (`R-SEGURANCA`).
