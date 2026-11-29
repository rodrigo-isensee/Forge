---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-changelog-data-ascii-limpa
commit: f03ddcebcbd053ac97e15f0aff4c153a0648d49e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (CHANGELOG-DATA-ASCII, E14.142, 1.ª rodada)

Base `c6edfe252eb2`, head `f03ddceb` (1 commit, 4 arquivos: `bin/forge-changelog`, `tests/test_changelog.py`, `tests/mutantes/v048-changelog-data-ascii.json`, fragmento em `changelog.d/`).

## Gatilhos
Gatilhos: validação de entrada em ferramenta que grava artefato de release (`CHANGELOG.md`).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

- **Correção:** `bin/forge-changelog:208` troca a classe Unicode pelo intervalo `[0-9]` com `re.fullmatch` (sem aceitar quebra de linha no fim). Algarismo arábico-índico e de largura total param em "Data no formato AAAA-MM-DD." antes de qualquer leitura ou gravação (a gravação fica nas linhas 241 e seguintes).
- **Todos os caminhos de gravação no `CHANGELOG.md`** (requisito do brief): só `bin/forge-changelog` grava o arquivo (procurei `CHANGELOG` em `bin/`, `scripts/` e `.githooks/`; os outros scripts só leem). Dentro dele há dois caminhos: `release` (linha 241), que grava versão e data, as duas agora conferidas com `[0-9]` (linhas 200 e 208), e `release --anexar` (linha 291), que grava só a versão já conferida com `[0-9]` (linha 272) e o texto dos fragmentos, que é prosa livre e não campo estruturado. A versão atual do manifesto também é conferida com `[0-9]` (linha 181). Nenhum campo estruturado gravado aceita algarismo fora do ASCII.
- **Teste:** `tests/test_changelog.py:186` cobre os dois sistemas de algarismo e confere que nada mudou: `CHANGELOG.md`, manifesto e fragmento. Rodei no head: OK.
- **Mutante M1** (`tests/mutantes/v048-changelog-data-ascii.json`, que volta para a classe Unicode): `bin/forge-mutante` no head deu `M1 · morreu · bin/forge-changelog:208`.
- **Proporcionalidade:** o impacto do defeito anterior era de integridade (cabeçalho de versão com data que os leitores com `\d` aceitam e as ferramentas externas talvez não), e só quem já roda a release o explorava. A correção é mínima e coerente com as conferências vizinhas.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, o teste novo e o mutante declarado, os dois rodados no head. Varreduras de segredos e de dependências não se aplicam: o diff não tem segredo, dependência nem workflow. CI do head: run 46207200195 no f03ddceb, conclusão success.
