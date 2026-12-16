---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 9d2ebc6869433eb084cf27820873c60fa16f1be6
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 selar-repositorio (E1.2493, PR 1558)

CI do head (`gh pr checks 1558`): tudo verde fora `catraca (conferência)`, que falhou (T1/R-CONTRIB: corpo do PR sem "Projeto de origem" e "Como medir" na rodada do CI). O corpo atual já traz as duas seções; falta rerodar a conferência (motivo escrito: texto do PR mudado depois da rodada). `bateria`, `catraca` e `bateria (pareceres)` esperam o parecer e o rótulo. Sem `- ci:` por isso: o head não está todo verde.

## Achados
- A1 (bloqueante) bin/forge-check:11439 · Provado: gerar com --codigo-em A, trocar a linha `Repositório:` por B (outro repo válido, mesma branch) e selar dá rc=0 e regrava Base-sha e Revisar-sha com os shas de B; o corpo segue com `git -C A worktree add ... <sha de A>`. Reprovar a divergência cabeçalho × corpo.
- A2 (bloqueante) .github/pull_request_template.md:1 · `catraca (conferência)` vermelha no head (T1/R-CONTRIB, corpo antigo do PR). O corpo foi corrigido; rerodar a conferência e confirmar o CI do head verde (PQ-N exige).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Selo calcula shas no repositório declarado | test_gerar_grava_a_linha..., test_o_selo_recalcula_os_dois_shas_no_codigo | n/a | passou |
| Tag homônima não sombreia (E1.2342) | test_tag_homonima_nao_sombreia... | ref solta × refs/heads | passou |
| Linha fora do cabeçalho não vale | test_a_linha_fora_do_cabecalho_nao_vale | limite do cabeçalho | passou |
| Sem a linha, nada muda | test_sem_a_linha_o_selo_segue_na_raiz, test_review_sem_a_linha_reprova_como_antes | ausência | passou (o 1.º passa também na base: controle, esperado) |
| Caminho inválido recusa (controle, worktree, sem git, subpasta, relativo) | 5 testes de `Recusa` | permissão/limite do repositório | passou |
| Linhas divergentes reprovam | test_linhas_divergentes_reprovam | duplicidade | passou |
| Reprova uma vez só | test_caminho_invalido_reprova_uma_vez | n/a | passou |
| Volta mantém Base-sha anterior | test_a_volta_mantem_o_base_sha_anterior_do_codigo | P5 | passou |
| Aviso lê a base no código | test_aviso_le_a_base_no_codigo, test_aviso_reprova_o_repositorio_invalido | base inexistente | passou |
| Ataque próprio: Repositório divergente do `--codigo-em` | script do QA (fora do repo) | integridade cabeçalho × corpo | FALHOU (A1) |

## Cenários e resultado real
- `python3 -I -m unittest discover -s tests -p test_selo_repositorio.py`: `Ran 17 tests ... OK`.
- Vermelho antes do verde: `bin/forge-testes --vermelho 327441778853614a630ebf1ccdb00d97a6c37bb8 --modulos test_selo_repositorio`:
  `vermelho: base=327441778853 head=9d2ebc686943 módulos=test_selo_repositorio` ... `contagem: não prova (passa na base)=1; prova (asserção)=15; prova (exceção)=1` (o 1 é o controle "sem a linha").
- Mutantes: `bin/forge-mutante tests/mutantes/v049-selar-repositorio.json tests/mutantes/v049-selar-repositorio-2.json`: SR1 a SR13 todos `morreu`. `--cobertura --base 327441778853...`: só linhas `coberta ... declarado, não provado` (sem condição sem mutante).
- Ataque: o selo aceita a edição do `Repositório:` porque `repositorio_do_brief` só valida o caminho (topo git, fora do controle), sem cruzar com o `git -C <repo> worktree add` do corpo; a saída mostra apenas `corrigido: Base-sha ... Revisar-sha ...`.
- Janela de carga: a mudança não é de velocidade nem E2E; n/a.
