---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.4
branch: melhoria/release-0.50.4-reval
commit: 30d71c7eea88aebf1a891e5593ae8b2d3e18b2d8
parecer: aprovado
afrouxa: sim
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: release-0.50.4 (E3.21, revalidação da leva no delta af6e3fd7..30d71c7e)

Volta da leva da 0.50.4. As rodadas anteriores (E2.4 em 39b8cbfa; E3.12 em d8e458db, republicada em af6e3fd7, `commit:` 13b57cdd, aprovado) ficam no git e não são recopiadas. Esta volta lê só o delta `af6e3fd7..30d71c7e`, da E3.18: o merge da develop com o PR 1633 e o fragmento dele anexado à seção 0.50.4 do `CHANGELOG.md`.

Gatilhos: execução fora do sandbox no atalho (`scripts/jarvis-forge`, base de objetos na abertura), git fora do sandbox, regras afrouxadas (da leva, sem mudança).

- ci: 30d71c7eea88aebf1a891e5593ae8b2d3e18b2d8 verde

## Delta lido
`forge-check parecer delta` (13b57cdd..30d71c7e, sem o que veio da base) dá "nenhum arquivo do domínio mudou". O que veio da base é o PR 1633, lido aqui porque o forge-fechar deu este parecer como desatualizado por `bin/forge-testes`.

`git diff --stat af6e3fd7..30d71c7e`: 10 arquivos. Fora de `docs/`, `tests/` e `CHANGELOG.md`, só `bin/forge-testes` (uma linha do mapa de testes afetados, que soma `test_jarvis_forge_base_abertura` à regra de `scripts/jarvis-forge`) e `scripts/jarvis-forge` (função `atualizar_base`). Nenhum arquivo de `.github/`, `hooks/`, `.githooks/` nem `docs/regras/` muda, e `tests/config.json` também não.

Os dois arquivos de código e os dois testes estão no Revisar-sha iguais ao `commit:` do parecer de segurança do 1633 (`git diff --stat 331b6768 30d71c7e` vazio): `docs/security/v049-jarvis-forge-base-abertura.md`, aprovado, sem achado, com os ataques P0.1 a P0.8 fechados pelo ID. Reli o código no Revisar-sha:
- `scripts/jarvis-forge:62-66`: `FORGE_BASE` aceita só 0 ou 1, antes de qualquer ação.
- `scripts/jarvis-forge:175-187`: só a `forge-copia` da vigente, em `python3 -I`, a partir do `~/Forge`, com `timeout 120`, entrada fechada, `umask 077` e recusa de registro que é link. A escrita nova é só esse registro, na pasta de estado do dono, fora do `allowWrite` do sandbox.
- `scripts/jarvis-forge:397`: roda uma vez por abertura, fora da sessão tmux já aberta; `--limpar` e `--atualizar-vigente` saem antes.
- `bin/forge-testes:283`: só lista de nomes de teste, sem caminho de execução novo.
- A linha do `CHANGELOG.md` é só texto. Nas linhas acrescentadas do delta, procurei forma de chave de serviço, chave privada e token literal, sem achado.

O 1633 não abre caminho novo para a leva: o atalho roda fora do sandbox por natureza e a nova chamada repete a forma do C4 (`scripts/jarvis`), já aprovada.

## Achados
- A1 (recomendado) bin/forge-copia:697 · não explorável: segue da 0.50.3 (cartão C-LIMPAR-SUJEIRA-POS-RENAME), sem mudança neste delta.
- A2 (recomendado) bin/forge-status:79 · fora do delta (G1.2): segue no cartão do parecer do 1627, sem mudança neste delta.
- A3 (recomendado) tests/catraca.py:1374 · não explorável: segue no cartão do parecer do 1630, sem mudança neste delta.

## Sondas

## Afrouxamento
Afrouxamento real: sim

A tabela da rodada E3.12 (no git, em af6e3fd7) segue valendo: 1603, 1606, 1621 e 1634 afrouxam de fato e têm o rótulo. O 1633 não afrouxa regra: só acrescenta uma chamada com teto, desligável, e não muda guarda nem teste protegido.

## Detalhe dos achados
A1, A2 e A3 seguem como na rodada E3.12 (severidade baixa, esforço P, dono `tech-lead`), sem mudança de estado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui: `tests.test_jarvis_forge_base_abertura` (17 testes, OK) e o linter de shell em `scripts/jarvis-forge` (rc 0). A suíte inteira fica com o CI do head. Faltam no PATH a ferramenta de segredos, a de dependências, o SAST e os linters de workflow; é uma lacuna, que os passos do CI cobrem, e o delta não toca workflow.
