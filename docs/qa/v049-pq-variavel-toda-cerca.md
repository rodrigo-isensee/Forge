---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pq-variavel-toda-cerca
commit: bf6f21888e0c707794d96435da92103e2a77176c
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 pq-variavel-toda-cerca (E1.2027), PR 1462

Contagem por severidade: 0 crítico, 1 alto, 0 médio, 0 baixo. Depois do head `bf6f2188` só entrou o commit de parecer do review (`2c07bc7b`, um arquivo em `docs/reviews/`); nenhum código novo.

## Achados
- A1 (bloqueante) tests/test_pq_sem_variavel_skills.py:37 · confirmado com sonda própria: a regex de abertura exige a marca colada ao fim da linha; "```text exemplo", "```shell-session", recuo e 4 crases não casam, o fechamento vira abertura e o bash seguinte sai como prosa. Regressão contra a base abe1253d.
- A2 (bloqueante) tests/test_pq_sem_variavel_skills.py:125 · nenhum teste cobre a classe do A1: o teste da cerca só usa marca colada e cerca única; o parse por abertura e fechamento (`_cercas`) não tem teste que caia com abertura com texto, recuo, 4 crases ou duas cercas seguidas. Falta teste que falhe antes da correção.
- A3 (recomendado) tests/test_pq_sem_variavel_skills.py:37 · lacunas que a base também tinha, mas a guarda diz "toda cerca": "``` bash" (espaço), "```bash {attr}", "```zsh", "```Bash", cerca recuada sh ou sem linguagem e "~~~" passam sem leitura. Decidir ler ou declarar o limite no docstring.
- A4 (recomendado) tests/mutantes/v049-pq-variavel-toda-cerca.json:1 · a spec muta só o texto da skill e só o teste de leitura da pasta; nada mata o mutante do parse (arquivo de teste não é mutável pelo `forge-mutante`). Aceito como prova manual para "volta a só bash" (abaixo), não para o parse.

## Sonda do A1 (A1 confirmado)
Cada caso vira `skills/esperar-estado/novo.md` numa cópia, rodado pelo `recusas()` da base (abe1253d) e do head (bf6f2188) contra o hook real. Todos trazem um bloco bash com `$TMPDIR` que o hook recusa; "PEGA" é a guarda acusar.

| Caso | base | head |
|---|---|---|
| "```text exemplo" e depois bloco bash | PEGA | passa (regressão) |
| "```shell-session" e depois bloco bash | PEGA | passa (regressão) |
| bash recuado em item de lista | PEGA | passa (regressão) |
| 4 crases ("````bash") | PEGA | passa (regressão) |
| bash simples (controle) | PEGA | PEGA |
| json e depois bash (controle) | PEGA | PEGA |
| "``` bash", zsh, sh recuado | passa | passa (A3) |

Na função isolada: com "```text exemplo" antes de um bash, `_cercas` devolve uma cerca de corpo vazio e o bloco bash fica fora de `blocos()` e de `sem_blocos()`.

## Critério → teste → resultado
| Critério (E1.2021) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhuma linha de comando da skill é recusada pelo hook | `test_a_nenhuma_linha_de_comando_da_skill_e_recusada_pelo_hook` | mínimo de 6 linhas lidas por `glob` | passou |
| Arquivo novo com `$TMPDIR` ao lado do envio reprova, e só ele | `test_b_arquivo_novo_com_tmpdir_ao_lado_do_envio_reprova` | forma recusada no meio da frase | passou |
| A forma boa segue liberada | `test_c_forma_literal_com_rc_entre_aspas_segue_liberada` | forma lida da SKILL.md | passou |
| A guarda lê cerca sem linguagem, sh, shell e console, e não lê json | `test_d_cerca_sem_linguagem_ou_sh_com_tmpdir_reprova_e_json_nao` | marca vazia; json fora | passou, mas não cobre A1 (A2) |
| A guarda não perde bloco bash ao lado de outras cercas | nenhum | cerca com texto na abertura, recuo, 4 crases | sem teste; falha na sonda (A1, A2) |

## Execução
- Local: `python3 -m unittest tests.test_pq_sem_variavel_skills` no head: 4 testes, OK.
- Vermelho oficial: `bin/forge-testes --vermelho abe1253d --modulos test_pq_sem_variavel_skills` saiu 1: `vermelho: base=abe1253d929c head=bf6f21888e0c`; os 4 testes `H=ok · B=ok · não prova (passa na base)`; "nenhum teste prova a mudança". Esperado: o código da guarda mora no próprio arquivo de teste, que a ferramenta mantém no HEAD; o oficial não pode provar este item.
- Vermelho manual (prova que basta para a classe "só bash"): em cópia, troquei `blocos` e `sem_blocos` pela leitura da base (só ```bash) e rodei o teste da cerca: `FAILED (failures=4)`, nas 4 marcas ("", sh, shell, console). Voltando ao parse novo, 4 testes OK. A prova manual basta para esse ponto; não basta para o parse (A2, A4).
- Mutantes: `bin/forge-mutante tests/mutantes/v049-pq-variavel-toda-cerca.json` recusado duas vezes pela carga (`load1/nproc 1.00 no teto 0.75 ou acima`, "Nada foi executado"): sem veredito da ferramenta. À mão, em cópia, inseri cada um dos 3 blocos (sem linguagem, sh, console) em `skills/esperar-estado/envio-longo.md` e rodei o teste de leitura da pasta: os 3 deram `FAILED (failures=1)`, mortos. A rodada oficial segue pendente (a cobrir na volta, `--base bf6f2188` com a mesma spec mais os mutantes do A2).
- Cobertura de guarda: o diff muda só código de teste e uma spec; nenhuma condição de `bin/`, `hooks/` ou `.githooks/`.
- CI: o `gh pr checks 1462` ainda traz as 10 partes da suíte pendentes e `bateria (pareceres)` falhada; sem linha `ci:` neste parecer.
- Janela de carga: `cpu.pressure` não lido (sandbox); a máquina esteve no teto de carga na hora dos mutantes.

## Parecer
Reprovado no head bf6f2188: 2 bloqueantes (A1, A2), 2 recomendados (A3, A4). A prova manual do "volta a só bash" basta; o parse novo é o defeito. Corrige o autor (regex de abertura tolerante a texto depois da marca, recuo e 4 ou mais crases, fechamento pelo mesmo comprimento) e traz teste que falhe na versão atual e a rodada de mutantes.
