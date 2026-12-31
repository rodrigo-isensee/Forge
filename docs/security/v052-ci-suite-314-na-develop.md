---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-ci-suite-314-na-develop
commit: 6cf8e88c0d310cd7f321d2687115e7df04826f81
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, suíte no 3.14 a cada junção na develop (PR 2047, E900.1459)

Aprovado, sem achado. O gatilho novo não dá permissão, segredo nem escrita a código de fora do repositório, e nenhum texto do PR chega a um comando.

- ci: 6cf8e88c0d310cd7f321d2687115e7df04826f81 verde
- afrouxamento real: não. O PR não deixa de provar nada antes da junção: a suíte no 3.14 já estava fora dele, `ci.yml` só muda um comentário, e a instalação e a fumaça no 3.14 seguem exigidas. O diff acrescenta uma prova depois da junção.

## Gatilhos
Gatilhos: CI/CD

## Detalhe dos achados
Leitura de `.github/workflows/diario.yml` inteiro e de quem lê execuções de PR no repositório.

- **Gatilho:** `pull_request` só com `closed` e só na `develop` (linhas 14 a 16). Não é `pull_request_target`, e o teste segue recusando esse. PR fechado sem junção pula os quatro jobs (linhas 31, 77, 101 e 176): abrir e fechar PR em série não ocupa máquina nem abre aviso.
- **Código de fora:** a suíte só roda com `merged` verdadeiro, no commit da junção (linha 41), ou seja, código já aceito na `develop`. O checkout não guarda credencial (linha 43), e em PR de fork o token é só de leitura.
- **Permissões:** o fluxo tem `contents: read` (linha 22). Só o job do aviso soma `issues: write` (linha 181), e ele não faz checkout nem roda código do repositório.
- **Segredo:** nenhum é citado; o aviso usa o token da própria execução.
- **Texto do PR em comando:** nenhum. Do evento entram só `merged`, `number` e `merge_commit_sha`, em `if`, `group` e `ref`. Título, corpo e nome da branch não são lidos. O aviso recebe por `env` o resultado dos jobs e o endereço da execução (linhas 184 a 190).
- **Ações:** as mesmas de antes, todas presas por sha; nenhuma nova.
- **Custo:** nenhum. O repositório é público e a máquina é a padrão; o grupo `junta` deixa uma rodada por vez.
- **Quem lê execuções de PR:** a execução nova fica no head do PR já fechado. `scripts/ci-reaproveita.py`, `.github/workflows/pareceres.yml` e `.github/workflows/obsoletas.yml` leem só o `ci.yml`; `bin/forge-fechar:1683` prova os checks exigidos só com `ci.yml` e `catraca.yml`; `espera.yml` só ouve esses dois. A execução do Diário não serve de prova para nenhum deles.

**O teste que mudou:** `tests/test_suite_partes.py` recusava qualquer `pull_request` no Diário e agora exige o bloco exato do fechamento na `develop`. A troca é o próprio requisito, e as condições têm teste e mutante próprios.

**Limites já declarados no PR, sem achado:** a junção de PR de fork não abre o aviso, e a rodada que espera pode ser trocada pela mais nova, que contém as anteriores. Nos dois casos a rodada do dia cobre a `develop`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Testes rodados à mão: os que o diff toca e os vizinhos do Diário, 38 verdes. A mutação das quatro specs do diff está verde no CI. O varredor de segredo e os dois analisadores de workflow não estão nesta máquina; os de workflow rodam no CI, em `bateria (passos)` ou `bateria (verificações longas)`, ambos verdes. O disparo real só se prova na primeira junção.
