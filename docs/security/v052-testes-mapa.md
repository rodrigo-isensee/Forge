---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-mapa
commit: fd6c838c191a48775a1a46ef0bbfe66585552037
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052-testes-mapa (PR 1963, E900.813)

O mapa do `bin/forge-testes` ganha três destinos: dois para o `bin/forge-mutante` e um para o `bin/forge-changelog`. Nenhum padrão mudou, nenhum destino saiu e nenhum código de decisão foi tocado.

- ci: fd6c838c191a48775a1a46ef0bbfe66585552037 verde
- afrouxamento real: não. Nenhum destino saiu do mapa, o plano dirigido só cresce e a suíte inteira do CI do PR segue igual. O corte local troca testes em diffs combinados (A1), mas ele é opcional, lista o que cortou e não substitui o CI.

## Gatilhos
Gatilhos: nenhum

O `bin/forge-testes` escolhe os testes locais; o parecer foi pedido no brief.

## Achados
- A1 (recomendado) changelog.d/v052-testes-mapa.md:2 · não explorável: "nada sai do plano" vale no plano dirigido, não no corte local: o teto de 1000 testes desloca outros módulos em 77 dos 230 pares medidos (ex.: `bin/forge-changelog` com `bin/forge-check` perde `test_forge_check_volta`). O CI roda todos.

## Sondas

## Detalhe dos achados
**O que foi conferido**
- Mapa, base contra head: mesmos padrões, na mesma ordem. Perdidos: nenhum. Ganhos: `test_changelog_contagens` (`bin/forge-testes:270`), `test_diario_mutantes_prazo` e `test_suite_partes` (`bin/forge-testes:298`).
- Plano dirigido: `bin/forge-mutante` vai de 21 para 23 módulos e `bin/forge-changelog`, de 11 para 12, sem perda. Sozinho no diff, cada um também não perde nada no corte local.
- `tests/test_testes_tocados.py`: as três listas esperadas e a do repositório de brinquedo só ganham nomes; nenhuma asserção saiu nem ficou mais frouxa.
- Nome hostil de arquivo: 14 formas dadas ao planejador (quebra de linha, CR, U+2028, espaço no fim, metacaractere de shell, forma de opção, `..`, caixa trocada, prefixo de pasta e o nome entre aspas que o git emite). Nas 14, base e head dão o mesmo resultado: suíte completa, por falta de mapa. Os destinos novos são constantes do código; o nome do arquivo não vira módulo nem comando por eles.
- Testes locais: `tests/test_forge_testes_corte_barato.py`, 17 verdes; `tests/test_testes_tocados.py`, 256 testes sem falha, 1 deles pulado pelo sandbox (leitura de processos). A primeira execução deste último parou no prazo de 119 s, sem veredito; a segunda, com prazo maior, terminou. Suíte e mutação: as do CI.

**A1** · severidade informativa · esforço P · dono: tech-lead. A medida cruzou cada um dos dois arquivos com os 115 de `bin/`, `hooks/` e `scripts/`, no `corte_local` (`bin/forge-testes:1008`), sem as varreduras por classe, que não ocupam vaga. O deslocamento é próprio do teto e vale para qualquer destino novo. Não há caminho de ataque: o corte só decide o que roda na máquina de quem envia, a saída nomeia os módulos cortados e o merge depende da suíte inteira no CI. Correção mínima: escrever "nada sai do plano dirigido" na entrada.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, comparação local dos planos da base e do head e os dois módulos de teste do diff. Varredura de segredos local não rodou; o diff só traz nomes de teste e a verificação do CI está verde.
