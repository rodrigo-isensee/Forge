---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-sem-git-herdado
commit: f93329197968f9f4a747e721bff63bcef5a5663e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049-testes-sem-git-herdado (E1.3568, PR 1693)

Primeira rodada, sobre `698e92a8..f9332919`: 4 arquivos, 165 linhas a mais e 2 a menos. O código que muda é só `sem_manutencao`, em `tests/ambiente_git.py`; o resto é teste, spec de mutantes e fragmento.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; o parecer foi pedido pelo brief, porque a mudança toca o ambiente dos testes de guarda.

## Achados

## Respostas ao brief
**Algum teste de guarda passa a rodar com menos do que rodava? Não.**
- Nenhum teste, asserção ou caso saiu. O diff só acrescenta 10 testes e 5 mutantes.
- A retirada exige o mesmo nome e o mesmo valor que já estavam no ambiente na carga do módulo (`tests/ambiente_git.py:32` e `:41`). O `GIT_DIR` que um teste forja depois continua no ambiente: provam `test_valor_definido_pelo_teste_depois_da_carga_continua` e o mutante que troca a comparação de valor pela de nome.
- Li seis testes que forjam `GIT_DIR` (`tests/test_adotar.py:147`, `tests/test_autorizacao.py:247`, `tests/test_conferencia_registrar.py:201`, `tests/test_forge_controle.py:118`, `tests/test_hooks.py:5065`, `tests/test_forge.py:1806`). Todos usam caminho dentro da pasta temporária do caso, que não coincide com o valor herdado.
- `scripts/suite-paralela.py:478` e `tests/guarda_git.py:21` também usam a função, mas já tiravam toda `GIT_*` antes dela: nada muda ali.

**Com `GIT_DIR` herdado apontando para uma isca, algo é gravado nela? Não, em quem passa por `sem_manutencao`.** Sonda local, com isca temporária comparada byte a byte antes e depois de `init`, `add`, `commit` e `tag`:

| Módulo | Herdado | Entradas mudadas na isca |
|---|---|---|
| base | `GIT_DIR` | 10 |
| base | sete variáveis juntas | 2 (e o commit falha) |
| head | `GIT_DIR` | 0 |
| head | sete variáveis juntas | 0 |

As sete: `GIT_DIR`, `GIT_COMMON_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY`, `GIT_NAMESPACE` e `GIT_PREFIX`.

Rodei também cinco alvos de guarda no head, com o ambiente limpo e depois com `GIT_DIR`, `GIT_WORK_TREE` e `GIT_INDEX_FILE` herdadas da isca: `test_forge.IsolamentoDoGit` (1 teste), `test_adotar` (24), `test_conferencia_registrar` (17), `test_forge_controle` (42) e `test_autorizacao` (35). Nos dois ambientes, o mesmo número de testes, todos OK, e a isca intacta.

**Afrouxamento real: não.** Nenhuma regra, trava, asserção ou teto muda.

## Limites, sem achado
- Chamada a `git` que não passa por `sem_manutencao` segue herdando o ambiente. É anterior a este PR, e o corpo dele a declara como outra fatia do cartão. A resposta acima não vale para a suíte inteira.
- Um teste que defina de propósito o mesmo valor herdado perde a variável. Não achei caso nos testes lidos, e o corpo do PR também o declara.
- As `GIT_CONFIG_*` ficam de fora da lista de propósito, como antes: a função as junta em vez de tirá-las.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head revisado (run 51441900443, `headSha` igual, `success`), com suíte 1 a 10, instalação, mutação da spec do diff, verificações longas, teto de pulados e catraca em `pass`. Pendente só `bateria (espera parecer)`.
- ci: f93329197968f9f4a747e721bff63bcef5a5663e verde

Rodei `RepositorioHerdado` e `SemManutencao` de `tests/test_ambiente_git.py` (14 testes, OK) e a sonda acima. Não rodei a suíte inteira nem a mutação localmente. `gitleaks`, `semgrep` e `osv-scanner` não estão no PATH; na leitura, o diff não traz segredo nem dependência.
