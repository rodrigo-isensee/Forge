---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-raiz-pedidos
commit: 1d3b3bae88cfa0bafa951096a291799100f68a86
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (FECHAR-RAIZ-PEDIDOS, `forge-fechar --raiz-pedidos`, I-273, PR 1504, E1.2283)

Base 8790562b, head de código 1d3b3bae (2 commits: o código e o realinhamento de 3 specs antigas). O diff de produção é de cerca de 12 linhas em `bin/forge-fechar`: a opção, a recusa de valor vazio ou que começa com `-`, a recusa nos modos `--lote`, `--laco`, `--corte` e `--promover`, e o repasse ao `forge-check pr` do passo 1 (real, por array com aspas; no `--dry-run`, por `printf '%q'`). As obrigações vêm do pedido E1.2265 e dos 6 ataques do rascunho, que o módulo de teste cita.

- ci: 1d3b3bae88cfa0bafa951096a291799100f68a86 verde

Comentário: `gh pr checks 1504` não lista nada (o PR está em rascunho e o `statusCheckRollup` vem vazio), então li a API de check-runs do commit 1d3b3bae (`gh api repos/.../commits/1d3b3bae.../check-runs`), run 49457592670 (headSha conferido): as 10 partes da suíte (python 3.12), `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (passos)`, `teto de pulados`, `instalação (python 3.14)`, `árvore já provada na develop`, `bateria (pareceres)`, `catraca (conferência)`, `catraca`, `mutação (lista das specs)` e as 4 `mutação (specs do diff)` concluídas em success; nenhum vermelho ou pendente. O remoto avançou para c7f90f05 só com o parecer de segurança (e4e3ac0b trouxe só o de review); o código segue em 1d3b3bae.

## Critério → teste → resultado
Módulo `tests.test_fechar_raiz_pedidos.RaizPedidos` (9 testes), sobre o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos; o falso grava os argumentos do `pr` separados por NUL, o que expõe a fronteira de cada um).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem a opção, o passo 1 sai igual (regressão) | `test_sem_a_opcao_o_passo_1_sai_igual` | argv exato do `pr`; nenhuma menção a `raiz-pedidos` | passou |
| Pasta com espaço, aspas e `$()` chega como 1 argumento; nada injetado; linha do passo colável no shell | `test_dir_com_espaco_aspas_e_subshell_chega_como_um_argumento` | `'`, `"`, `$(touch ...)`, `;`, espaço; arquivo `INJETADO` ausente nas duas pastas | passou |
| `--dry-run` mostra a opção com `%q` no passo 1 e não chama o check | `test_dry_run_mostra_a_opcao_no_passo_1_sem_chamar_o_check` | espaço escapado; zero chamadas | passou |
| `--dry-run` sem a opção não a mostra | `test_dry_run_sem_a_opcao_nao_mostra_a_opcao` | ausência no texto | passou |
| Valor que começa com `-` recusado antes de qualquer chamada | `test_dir_com_hifen_e_recusado_antes_de_tudo` | `-x`, `--dry-run`, `--help`; rc 1; zero chamadas | passou |
| Opção sem valor ou com valor vazio recusada antes de qualquer chamada | `test_sem_valor_ou_valor_vazio_e_recusado` | fim da linha e `""`; rc 1; zero chamadas | passou |
| Pasta que o forge-check recusa para no passo 1, sem PR nem merge | `test_dir_que_o_check_recusa_para_no_passo_1_sem_pr_nem_merge` | `CHECK_RC=1`; só 1 chamada registrada (o `pr`) | passou |
| `--lote`, `--laco`, `--corte`, `--promover` recusam a opção antes de qualquer chamada | `test_modos_que_nao_repassam_recusam_a_opcao` (4 subtestes) | mensagem de cada modo; rc 1; zero chamadas | passou |
| `--sem-limpar` repassa; `--limpar` não chama o `pr` | `test_sem_limpar_repassa_e_limpar_nao_chama_o_check` | `--limpar` sem nova chamada do `pr` | passou |

## Cenários e resultado real
- **Teste local, só o afetado:** `python3 -m unittest tests.test_fechar_raiz_pedidos` rodou dentro de `bin/forge-testes --vermelho` (a coluna `H=ok` abaixo é a execução no head): os 9 passaram. A suíte inteira não foi rodada à mão (PARECER-LE-O-CI); vale o run citado.
- **Vermelho antes do verde** (`R-QA`): `bin/forge-testes --vermelho 8790562bdc5ed1c806bba4ffb844e6499a2cd4a9 --modulos test_fechar_raiz_pedidos`, rc 0, saída: `vermelho: base=8790562bdc5e head=e4e3ac0b779e módulos=test_fechar_raiz_pedidos (restrito por --modulos)`; revertidos à base `bin/forge-fechar`, o fragmento de changelog e `docs/reviews/v049.md`; contagem `não prova (passa na base)=2; prova (asserção)=7`. Os 7 que provam são `H=ok · B=falha`. Os 2 que passam na base são os controles de regressão (`test_sem_a_opcao_o_passo_1_sai_igual` e `test_dry_run_sem_a_opcao_nao_mostra_a_opcao`): a obrigação deles é "sem a opção nada muda", que a base cumpre por definição; o mutante que tira o repasse (`bin/forge-fechar:2527`) os protege do outro lado. Aceito.
- **Cobertura da lista de mutantes contra o diff** (`bin/forge-mutante --cobertura --base 8790562b`): `:239`, `:240`, `:259`, `:279`, `:285`, `:295` e `:2527` cobertas pelos 8 mutantes da spec `v049-fechar-raiz-pedidos.json`; `:295` e `:2252` também pelas specs antigas realinhadas. Única linha sem mutante: `bin/forge-fechar:2503`, `passo 1 "pareceres: $check pr ... ${raiz_pedidos:+ ...}"`, que a ferramenta marca "texto sem mutante": é a mensagem do passo, sem decisão; o repasse real é a linha `:2527`, coberta. Sem linha de guarda descoberta.
- **Os 8 mutantes declarados:** a rodada local (`bin/forge-mutante tests/mutantes/v049-fechar-raiz-pedidos.json`) saiu sem executar nada, 3 vezes: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima` (sem veredito, não aprovação). A prova vale pelo CI do mesmo head: `mutação (specs do diff) (tests/mutantes/v049-fechar-raiz-pedidos.json)` verde no run 49457592670, cujo log mostra `morreu` para as guardas `bin/forge-fechar:239` (`shift 2`), `:240` (valor com `-`), `:259` (`--lote`), `:279` (`--laco`), `:285` (`--corte`), `:295` (`--promover`) e `:2527` (duas vezes: sem repasse e repasse sem aspas), sem sobrevivente. As 3 specs antigas realinhadas (`mp1311-fechar-cartao`, `v047-integracao-em-lote-2`, `v0480-fechar-busca-pareceres`) também verdes no CI; só o `de`/`para` acompanha a linha nova, a troca é a mesma de antes (AR-12), nenhuma afrouxou (conferido no diff).
- **As recusas antes de qualquer chamada:** os testes de hífen, de valor ausente ou vazio e dos 4 modos afirmam `self.chamadas() == []` (nenhum `gh`, `git` remoto ou `forge-check`) e rc 1 com a mensagem do `die`; passaram no head e falham na base. Os mutantes das guardas `:239` e `:240` matam a retirada das duas guardas de valor, e os de `:259` a `:295` a de cada modo.
- **Sondas fora da tabela** (lidas no diff, sem teste novo, a tabela já decide): o recomeço depois do merge da base (passo 2b) roda `args_originais`, que já carrega a opção, então o repasse sobrevive ao `--trazida`; o laço chama o `forge-check pr` por conta própria, por isso recusar a opção nele é o certo e evita o pior caso (aceita e ignorada); as variáveis `raiz_pedidos` e `raiz_check` nascem vazias, sem herdar o ambiente; quem confere a pasta é o forge-check (teste do `CHECK_RC=1`).
- **Janela de carga** (cgroup, sem `cpu.pressure`; `cpu.stat`): `usage_usec` 173245347011 no início e 173405038268 no fim da sessão; `nr_throttled` 257615 e 257641. A máquina ficou acima do teto da ferramenta de mutação, por isso a mutação local não rodou e a prova de mutação é a do CI. O teste afetado e o vermelho, de 15 s, rodaram.
- **Acessibilidade e E2E de navegador:** n/a, o diff é só de linha de comando.

## Bugs
Nenhum bug aberto.
