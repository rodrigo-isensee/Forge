---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.8
branch: melhoria/v049-release-0498b
commit: cd68a8f9d9ff19f3a9733df8058f4947803cbd36
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: release-0.49.8 (E2.4)

Leva da 0.49.8 contra a main: `origin/main..cd68a8f9` (junção da marca, PR 1449), 24 PRs e a marca. Cada item já passou pelo portão de segurança no próprio PR; aqui o conjunto: interações, regressões entre PRs e regras afrouxadas.

Gatilhos: hook conformidade (autoria do clone, releitura das aspas), controle de portão (forge-check entrega/brief/publicar, catraca), merge automático na develop (forge-fechar --esperar-pareceres), workflows do CI, afrouxamentos rotulados.

- ci: cd68a8f9d9ff19f3a9733df8058f4947803cbd36 verde

## Conjunto lido
- Código do domínio no diff: `hooks/conformidade.py`, `bin/forge-check`, `bin/forge-fechar`, `bin/forge_repo_codigo.py`, `bin/forge-contador`, `bin/forge_pareceres.py`, `bin/forge-changelog`, `bin/forge_tamanho.py`, `bin/forge_apoio_testes.py`, `.github/workflows/ci.yml` e `diario.yml`. Nada em `.githooks/`, `scripts/` nem `tests/catraca.py`.
- Catraca: `git diff origin/main...cd68a8f9 -- tests/catraca.py` vazio. O PR 1432 (exigia a publicação) e a reversão 1444 se anulam; a catraca da versão fica como na main.
- Autoria do clone (PR 1417 e 1443): o hook grava o registro do clone só na pasta de controle (`O_NOFOLLOW`, `dir_fd`, trava), com o clone filho direto da área e o `origin` lido do disco igual ao da sessão (`hooks/conformidade.py:4580`, `:4594`, `:4677`); o `publicar` lê só os registros da pasta de controle, recusa link e arquivo rastreado (`bin/forge-check`, `autorias_do_publicar`). Sem a 1432, esse registro ainda não é exigido: nada a menos que na 0.49.7.
- Releitura das aspas (1441): só acrescenta uma segunda leitura da palavra com aspa literal; aperta, não afrouxa.
- `--esperar-pareceres` (1446): base presa a `origin/develop` (`bin/forge-fechar:310-314`, outra base morre); incompatível com `--promover`, `--corte`, `--laco`, `--lote`, `--limpar`; o head só avança por commit de um pai que toca só o parecer do pedido (A/M, 100644, nome sem barra nem `README`/`_*`); passos 4 e 6 seguem presos aos checks do head. Não alcança `homolog` nem `main` (`R-MAIN`).
- Entrega (1430, 1434) e brief (1440): o `escopo: ok (declarado no brief)` da forma antiga só vale com brief selado no `## Histórico` e com a mesma Base e Base-sha; brief fora dos selos reprova. Sem rótulo no PR 1430, mas a troca de `confira` por `ok` fica presa ao selo; a tabela do PR 1449 já a registra.
- `forge_repo_codigo.py` (1437): `git -C <caminho> rev-parse` por lista, sem shell, sem `GIT_*` herdadas, com timeout; ainda sem ligação aos portões.
- Workflows: `PR_NUMBER` entra por `env:` (número do evento, sem interpolação em `run:`); `PARTE` da matriz fixa `[1,2,3]` validada; ações fixadas por SHA sem mudança; `permissions` inalteradas; o `apt-get update` lê só as fontes do Ubuntu e o install segue falhando fechado.
- `forge-contador` (1439): log separado por NUL, assunto sem controle no terminal (`CONTROLE` mantido); só conta.
- Segredos: diff varrido pelas formas de token de forja, chave de nuvem, chave privada e token de chat; nenhuma ocorrência.

## Regras afrouxadas
Afrouxamento real só no 1417 (ADR 0019, pela decisão do dono de 2026-12-12 21:47, D-4, limitada às cópias da área liberada do mesmo repositório) e no 1444 (`R-CONFORMIDADE`, `R-QA`, pela decisão do dono de 2026-12-13 13:49, reversão do 1432; soma zero contra a main). Os demais rótulos da tabela do PR 1449 não tiram trava. Nenhuma interação entre os PRs abre caminho que cada um, sozinho, fechava.

## Riscos aceitos e ferramentas
Sem risco aceito novo além dos dois afrouxamentos com decisão do dono. Ferramentas: git e gh (leitura). A ferramenta de segredos, a de dependências, o SAST e os linters de workflow não estão no PATH (lacuna; os passos do CI cobrem). Suíte inteira: CI da develop no cd68a8f9 (run 49191669814, push, `completed`/`success`).

## Parecer
Aprovado: a leva não traz regressão de segurança entre PRs, a catraca é a da main e os afrouxamentos têm a decisão do dono.
