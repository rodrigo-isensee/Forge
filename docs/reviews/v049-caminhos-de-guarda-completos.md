---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-caminhos-de-guarda-completos
commit: 33f23a1142afbd3fe9a779eadecd769f90873636
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049, caminhos de guarda completos da marca sem guarda (PR 1694)

Escopo: diff `origin/develop...33f23a11` (E1.3535, revisto na E1.3570): `bin/forge-changelog`, ADR 0021, `tests/test_changelog_guarda.py`, duas specs em `tests/mutantes/` e o fragmento do changelog. Um comportamento, dentro do teto H1.

## Achados
- A1 (recomendado) bin/forge-changelog:42 · a lista ainda não cobre `templates/projeto/.github/workflows/` (CI dos projetos), `tests/neutralidade.py` (já em TESTES_DE_CONTROLE do forge-check), `.claude/settings.json` (sandbox do Forge), `templates/projeto/.forge/config.json` nem `templates/projeto/.devcontainer/`
- A2 (recomendado) bin/forge-changelog:229 · já existia: caminho com acento escapa da lista, porque o git o devolve entre aspas. Reproduzido: commit que só cria `bin/ação.py` dá rc 0 em `sem-guarda-cabe`. Conserto: `git diff -z` e separar por NUL

## Parecer
Aprovado. Faz o que o item pede, nem mais, nem menos. Os dois achados são recomendados: nenhum é regressão deste diff, e o cartão fixa seis caminhos.

Respostas pedidas:
- **Os seis são guarda de fato?** Sim. `scripts/` tem o atalho da sessão, a conferência de promoção e o executor da suíte; `.githooks/` e `templates/projeto/.githooks/` barram o envio; `migrations/` muda a proteção do projeto na atualização; `stacks/` traz as regras de segurança e as tarefas pesadas; `tests/catraca.py` barra o PR no CI.
- **Algum caminho antigo saiu?** Não. Comparei a constante da `origin/develop` com a do head sobre os 10818 arquivos da árvore: nenhuma entrada removida, 107 arquivos cobertos antes e 165 agora, nenhum perdido. O `\n` somado ao caminho não muda o casamento por prefixo das entradas antigas.
- **A ADR 0021 diz o mesmo que a constante?** Sim, item 3: as mesmas doze entradas, com `tests/catraca.py` como arquivo exato. O resíduo do item 5 segue verdadeiro.
- **Falta algum caminho?** Sim, os do A1, para outro cartão. `.claude-plugin/` fica fora por necessidade: toda release muda a versão ali.
- **Há afrouxamento real?** Não. A lista só cresce, e a marca fica mais difícil de obter. A troca no mutante M21 de `tests/mutantes/v049-versao-escritor-unico-3.json` só acompanha a linha mudada.

Testes: cada caminho novo tem caso de recusa na `release --sem-guarda`, de rename para fora e, na catraca, de nome vizinho que não casa. Há um mutante por caminho e um para o arquivo exato.

Verificadores: `python3 -m unittest tests.test_changelog_guarda`: 35 testes OK. Mutação e suíte só pelo CI: no head, as duas specs do diff e as dez partes da suíte passaram; só `bateria (espera parecer)` está pendente.

- ci: 33f23a1142afbd3fe9a779eadecd769f90873636 verde
