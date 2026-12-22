---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-sem-vez-rodada
commit: 245b4274e3dd5ae6a607b07fb9d20ce8853dab32
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (semáforo PR-2, o --rodada vencido sem a vez sai 4, PR 1654)

Etapa E1.3303, sobre a entrega da E1.3299. O diff foi lido contra a base b673bde27, em dois commits. O primeiro, `test(...)`, traz o C3 e o C4 vermelhos na develop. O segundo, `fix(pesado)`, os deixa verdes. Código de produção: `hooks/pesado.py` (+16/-3) e o mapa de `bin/forge-testes` (2 linhas). Fica bem abaixo do teto H1.

## Achados
- A1 (recomendado) bin/forge-testes:244 · O `test_semaforo_carga` entrou nas regras de `bin/forge-mutante` (:244) e de `hooks/pesado.py` (:275) sem o motivo no comentário. As outras entradas do mapa o trazem. Acrescente, por exemplo, "E1.3299: o C4 copia o forge-mutante e roda o hook".
- A2 (recomendado) tests/test_semaforo_carga.py:96 · Antes de `class SemaforoSobCarga(PastaDeBrinquedo)` há só uma linha em branco. No resto do arquivo as classes de topo são separadas por duas.

## Parecer
Aprovado. O PR faz o que o corte PR-2 pede, nem mais nem menos.

O que muda:
- No ramo "prazo vencido" de `esperar_a_vez` (`hooks/pesado.py:547-549`), só o `--rodada` imprime o motivo R-TETO e sai com o `SAIDA_SEM_VEZ` do `bin/forge_semaforo.py`.
- O sandbox sai com o `SAIDA_SANDBOX` do mesmo módulo (`:591`).
- O PreToolUse comum segue com o aviso e a saída 0. O mutante e a suíte dirigida continuam recusando antes.

Correção da saída: o `sys.exit` está dentro do `try`, e por isso o `finally` (`:553-555`) ainda fecha o `preso` e apaga a senha da fila. A rodada que sai sem a vez não deixa senha órfã.

Carga do contrato: o `contrato_da_rodada` carrega o módulo pelo caminho do próprio plugin (`Path(__file__)...bin/forge_semaforo.py`), e só com `--rodada`. O módulo só importa a biblioteca padrão e define constantes, sem efeito ao carregar. Sem o arquivo, o hook sai 1 antes de pedir a vez, e o cliente lê isso como `sem_vez` (`forge_semaforo.py:43`). É falha fechada, e o docstring documenta o comportamento.

Fonte única: as constantes não estão duplicadas. O hook e o cliente leem o mesmo módulo, o que fecha o ataque (b) pelo contrato e não por número solto.

Arquivos fora da lista original (DECISÃO TÉCNICA, brief resselado), os três justificados:
- Em `tests/mutantes/v048-pesado-fila-real.json`, o `de` do mutante da saída do sandbox acompanha a linha que mudou. A guarda e o `para` são os mesmos, e o CI matou a spec ("mutação (specs do diff)" verde para as duas specs).
- O mapa de `bin/forge-testes` inclui o `test_semaforo_carga` nas regras dos dois arquivos que o teste agora executa. Isso é exigido pelo `MapaCobreOQueOsTestesLeem`. A regra de `bin/forge_semaforo.py` (:263) já o tinha.
- As listas esperadas em `tests/test_testes_tocados.py` seguem o mapa.

Conflito com o PR 1641 (`melhoria/v049-vd3-sem-marca`, head bbca00358), que também toca `bin/forge-testes`:
- O 1641 muda a tupla `FORGE_CHECK` (linha ~175). Este PR muda as linhas 244 e 275. Os trechos são distantes.
- `git merge-tree --write-tree 245b4274e origin/melhoria/v049-vd3-sem-marca` sai limpo.
- O merge com a `origin/develop` atual (11 commits à frente) também sai limpo.
- Risco de conflito textual: nenhum. Quem entrar depois só confirma, no `forge-check pr`, que o patch não mudou.

Guardas e mutantes. As linhas de guarda mudadas são quatro:
- o `if RODADA:` (:547);
- o `sys.exit` do sem-vez (:549);
- o `sys.exit` do sandbox (:591);
- a condição do `CONTRATO` (:584).

Cada uma tem mutante declarado em `tests/mutantes/v049-semaforo-sem-vez-rodada.json`, que traz seis no total, também a troca 4→3 e o silêncio do stderr. Cada mutante tem teste de comportamento do ramo de falha, que roda o hook ou o `forge-mutante` real em subprocesso com o ambiente montado do zero. O CI os matou todos.

O único teste que lê a fonte é `test_so_o_modulo_chama_o_rodada`. Ele cobre o ataque (c), não uma guarda, e afirma o conjunto exato de chamadores, o que dispensa o mínimo do item 11.

Rodei localmente `tests.test_semaforo_carga` e o teste do ramo PreToolUse que o mutante do `if RODADA` usa: 7 testes, OK em 15 s.

Regras de leitura do `docs/engineering/praticas.md` que alcançam o diff:
- Nomes e tamanho: `contrato_da_rodada` e `fila` dizem o que são. A extração da `PastaDeBrinquedo` evita duplicar o `setUp` entre C1/C2 e C3/C4, sem mexer nas asserções de C1 e C2.
- Regras com ID e ADRs: cita R-TETO pelo ID. O hook segue com `-s -E` (AR-5), sem mudança. ADR 0009, sandbox: o sandbox segue com saída própria e distinta do sem-vez.
- Segurança: é do parecer do `security-engineer` (`R-SEGURANCA`), e aqui não a refaço.
- Commits: o vermelho vem antes do verde, em Conventional Commits em português, um por mudança coerente.

Pendente fora do código, sem bloquear este parecer: a D1 do desenho aperta a regra. O `forge-mutante` lançado fora de uma chamada Bash passa a recusar acima do teto de carga. Ela vai ao dono antes do merge (`R-DECISAO`). O PR a declara, traz o critério de reversão e o título diz "aperta, não afrouxa". O merge espera essa resposta.

- ci: 245b4274e3dd5ae6a607b07fb9d20ce8853dab32 verde
gh pr checks 1654 no head (run 50981967675): todos pass, inclusive suíte 1-10/10, instalação e mutação das duas specs do diff; só `bateria (espera parecer)` pendente, que espera os pareceres.
