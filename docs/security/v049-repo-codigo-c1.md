---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-repo-codigo-c1
commit: d2f05a7ae08bf40bde28328ff1d197ef9a1581c0
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (parecer delta com --repo e Repositório de código:, PR 1533)

Etapa E1.2376, brief v049-security-engineer-509, Revisar-sha d2f05a7a, base e2259c84. 1.ª rodada: diff inteiro lido (`bin/forge-check`, `tests/test_parecer_delta.py`, `tests/mutantes/v049-repo-codigo-c1.json`, fragmento do changelog) e o `resolver_repo` de `bin/forge_repo_codigo.py` que ele passa a chamar.

- ci: d2f05a7ae08bf40bde28328ff1d197ef9a1581c0 verde

Contagem por severidade: crítica 0, alta 0, média 1, baixa 2. Veredito: reprovado (A1 bloqueante: uma conferência fica mais fraca no modo de dois repositórios).

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`), execução de subprocesso (git) com caminho vindo de entrada (linha do pedido e `--repo`).

## Ataques do brief
Sondas num par de repositórios descartáveis da área temporária (o harness `Repositorio` de `tests/test_volta_por_delta.py`).

1. **Caminho do --repo e da linha (fora da raiz, link, relativo, cerca):** `--repo` aponta para subpasta do código (`src/`): resolve para a raiz pelo `rev-parse --show-toplevel`, certo. Pedido fora de `docs/pedidos/` (`pedido: ../fora.md`): `caminho_do_pedido` levanta `PedidoFora` e nada muda (rc 2, `commit ... não existe`), sem ler a linha de um pedido forjado. Linha relativa ou divergente: rc 2; dentro de cerca: ignorada (`resolver_repo`, já revisado no PR 1437). Nenhuma escrita fora da raiz, salvo o `git fetch` da base, que já existia e agora cai no repositório do código.
2. **rc 3:** pasta comum no `--repo` ou na linha: rc 3 com a mensagem do `resolver_repo` passada por `sem_controle` (sem linha forjada na saída); `--repo` vence a linha (testes `RepositorioDeCodigo` verdes localmente, 12 de 12). Linha com NUL: traceback e rc 1 (A3), falha fechada.
3. **Repositório hostil (conteúdo versionado):** com o `raiz` trocado em `bin/forge-check:5029`, todo o resto do `parecer_delta` passa a ler documentos de controle no repositório do código, onde nenhum parecer mora: o QA de `testes_do_qa` (`:5043`) e o aceite do usuário de `veredito_do_parecer` (`:5068`, via `aceite_do_usuario`). Um `docs/qa/<pedido>.md` ou `docs/security/aceites/<pedido>.md` commitado no código decide o `dispensado:` e o `revalida:` (S1, S2). O PR diz "onde não há pareceres", mas nada o garante (A1).
4. **Repositório hostil (config local):** com a linha do pedido, o `git fetch` de `base_do_delta_em_dia` (`:4672`) roda com a config local do repositório declarado; `remote.origin.uploadpack` dela executou um comando local (A2).

## Achados
- A1 (bloqueante) bin/forge-check:5029 · trocar `raiz` pelo repositório do código faz testes_do_qa (:5043) e o aceite do veredito (:5068) lerem docs/qa e docs/security/aceites do código: QA ou aceite forjado lá dispensa teste e dá `revalida: não` (S1, S2)
- A2 (recomendado) bin/forge-check:4672 · não explorável: exige escrita prévia no .git/config local e na linha do pedido; o fetch da base usa a config do repositório declarado (uploadpack executou, S3); sem fetch no modo de dois repositórios
- A3 (recomendado) bin/forge-check:4994 · linha `Repositório de código:` com NUL derruba o comando com traceback (ValueError do subprocess, rc 1); capturar ValueError como recusa rc 3, como o OSError

## Sondas
- S1 · parecer de review em c1 na raiz dos docs; no código, commit só de tests/test_app.py e depois docs/qa/p1.md aprovado com commit dele; `parecer delta docs/reviews/p1.md --repo <código>` · espera: no dominio: "tests/test_app.py" · obtido: dispensado: "tests/test_app.py" e revalida: não
- S2 · parecer de segurança riscos-aceitos em c1 sem aceite na raiz dos docs; no código, docs/security/aceites/p1.md com aceite: sim e commit: c1; `parecer delta docs/security/p1.md --repo <código>` · espera: revalida: sim (este parecer barrou) · obtido: revalida: não
- S3 · código com merge de outra branch fora da origin/develop e `remote.origin.uploadpack=touch <marca>; git-upload-pack`; pedido com a linha apontando para ele; `parecer delta docs/reviews/p1.md` · espera: nenhum comando da config · obtido: a marca criada, rc 0

## Detalhe dos achados
**A1 (média).** Evidência: `bin/forge-check:5029` reatribui `raiz`; depois dela, `testes_do_qa(raiz, ...)` (`:5043`, lê `documentos(raiz, "qa", fim)`) e `revalida_do_parecer(raiz, ...)` (`:5068`, que chama `aceite_do_usuario(raiz, pedido, commit, fim)`, `:1480`/`:2527`) leem do git do código. Caminho de ataque: quem commita no repositório do código (autor da entrega, contribuidor do repositório de código, que não tem os hooks e pastas de dono do repositório dos documentos) grava um QA aprovado ou um aceite com `aceite: sim`; o `parecer delta` lido pelo revisor na volta esconde os testes mudados ou diz que um `riscos-aceitos` sem aceite real segue valendo. O aceite é decisão do usuário (`R-DECISAO`, `R-SEGURANCA`) e não pode ser lido de onde ele não o grava. Antes do PR, nesse modo o comando saía rc 2 (falha fechada). O `forge-check pr` não muda e segue o portão; o dano é a revalidação dispensada por uma linha falsa. Correção mínima: separar as duas raízes. Commits, diff, branch e base vêm do código; QA, aceite e pareceres paralelos vêm da `--raiz` dos documentos (no disco, `ref=None`, como o `pr` lê). Se for preciso fazer agora, basta, no modo de dois repositórios (raiz do código diferente da `--raiz`), deixar `dispensados = set()` e ler o aceite da `--raiz`. Testes: S1 e S2 viram casos de `RepositorioDeCodigo`, com o mutante do lado certo. Esforço P. Dono: o autor do corte C1 (E1.2372).

**A2 (baixa).** O `git()` neutraliza `core.fsmonitor`, `core.hooksPath` e os filtros (`GIT_NEUTRO`, `:613`), mas não as chaves de transporte do `fetch` (`remote.*.uploadpack`, `core.sshCommand`, `credential.helper`). Já valia para a `--raiz`. A novidade é que um texto do pedido agora escolhe o repositório. Para explorar, é preciso ter escrito antes no `.git/config` local (por exemplo, um arquivo baixado com `.git/` dentro) e na linha do pedido. Correção mínima: no modo de dois repositórios, não fazer o fetch (o aviso de "sem rede" já falha fechado). Cartão à parte para endurecer o fetch em `GIT_REDE`. Esforço P. Dono: o autor do corte C1; o cartão de `GIT_REDE`, a quem tem o `git()`.

**A3 (baixa).** `raiz_git` (`bin/forge_repo_codigo.py:74-76`) captura `OSError` e `TimeoutExpired`, mas não o `ValueError` do NUL. O `repo_de_codigo` (`bin/forge-check:4994`) também não, e o `sem_git_que_falha` só captura `OSError`. Resultado: traceback com rc 1, sem delta e sem "nenhum". Falha fechada, mas saída fora do contrato. Correção mínima: tratar `ValueError` como recusa rc 3 num dos dois lugares, com teste. Esforço P. Dono: o autor do corte C1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `python3 -m unittest tests.test_parecer_delta` (12 ok) e sondas locais em repositórios descartáveis. A suíte inteira é o CI do head, todo verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`. As varreduras de segredo e de análise estática não foram usadas: o diff não tem segredo nem dependência.
