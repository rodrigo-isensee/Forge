---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-clone
commit: a9f479af43a8530f4dcb32cd545a7fd699699127
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049 · PR-3b autoria do parecer em clone da área (PR 1417, E1.1675, rodada 2)

- ci: a9f479af43a8530f4dcb32cd545a7fd699699127 verde

`gh pr checks 1417` no head a9f479af (`headRefOid` conferido, PR em rascunho): suíte 1 a 10/10, instalação, árvore já provada, teto de pulados e `bateria (pareceres)`, `(passos)`, `(verificações longas)`, `(python 3.14)` passam; ficam de fora, como o brief manda, `catraca` (vermelho do H1 da rodada anterior, tratado pela linha `teto:` do corpo do PR; espera parecer e rótulo), `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Escopo e delta
Não existe parecer de QA da rodada 1 deste PR na branch (`forge-check parecer delta docs/qa/v049-catraca-autoria-clone.md`: "No such file or directory"; a rodada 1 do QA foi a volta de testes E1.1637, sem parecer gravado). Sem parecer anterior, o escopo é `completo`: o diff do PR contra a base c47babc8, e o delta 62e8d029..a9f479af conferido à parte. Delta sem o merge da develop (fdf3a791): `286de3e2` (código: N8 em `clone_da_area` e `manifesto_do_forge` no `bin/forge-check`; `forge` no `pasta_de_controle_do_clone` e uma leitura de `contrib()` no `registro_sob` do hook), `0f3af609` e `a9f479af` (testes e mutantes), `a106b91f` (o `de` das specs M17, M40, M42 alinhado). Não há achado de rodada 1 aberto: o que existia eram os 6 mutantes vivos da E1.1637 (M3, M19, M20, M25, M31, M32), todos mortos abaixo, com os testes de 7b21c803 e o campo `testes` apontado em 62e8d029.

## Execução
- Carga (cgroup, sem `cpu.pressure`): `cpu.stat` no início, `nr_throttled 82493` de `nr_periods 126432` (acumulado do contêiner); o `forge-mutante` leu load1/nproc 0.00 nas rodadas que rodaram. Uma tentativa foi recusada pelo semáforo (load1/nproc 1.00, teto 0.75) sem executar nada, e repetida depois de 60 s com a máquina livre; nenhum mutante foi morto à mão, todos pelo `forge-mutante` oficial.
- `python3 -m unittest tests.test_autoria_clone tests.test_ambiente_git`, sem carga paralela: `Ran 50 tests in 75.101s OK`, nenhum pulado.
- AR-4: `tests/test_autoria_clone.py` monta o ambiente pelo ponto único `sem_manutencao` e `test_ambiente_git.LeituraEstatica` passa (era o defeito (b) da E1.1637). AR-5: o diff de `bin/forge-check` e `hooks/conformidade.py` não adiciona `python` nem `subprocess`.
- Vermelho, `bin/forge-testes --vermelho c47babc86d60d5988f9a417ec42c68965001ba00 --modulos test_autoria_clone`:
```
vermelho: base=c47babc86d60 head=a9f479af43a8 módulos=test_autoria_clone (restrito por --modulos)
contagem: não prova (passa na base)=8; prova (API ausente)=2; prova (asserção)=20
```
Os 8 que passam na base são guardas negativas que a base já cumpria (sessão do Forge sem `agent_id`, Bash, raiz e worktree sem registro, PreToolUse intocado, subagente na própria cópia): a base não grava nada nesses casos, e eles protegem a nova marca `so_clone` contra regressão, o que os mutantes 3B-M1, M2, M6 e M44 a M46 provam. Os testes do delta (N8 e a linha `com_versao` da paridade) provam em `test_paridade_area_e_pasta_de_controle` (API ausente na base).
- Mutantes, `bin/forge-mutante` nas 7 specs `tests/mutantes/v049-e1819-3b*.json` numa rodada só: 53 de 53 `morreu`, incluindo 3B-M3, M19, M20, M25, M31 e M32 e os do delta M48 a M54 (M42 e M54 um por operando da base da pasta de controle). M28 e M43 morreram por `(erro)` com o controle verde (vale como morte). Nenhum `sobreviveu` nem `sem veredito`.
- Specs realinhadas, `bin/forge-mutante tests/mutantes/v0481-g2-1-publicar-3.json tests/mutantes/v0481-g2-publicar-caminho.json` (rc 0): M17, M18, M19, M20, M38, M39, M40, M41, M42 `morreu` (M40 e M42 por `(erro)`).
- Cobertura, `bin/forge-mutante --cobertura --base c47babc86d60d5988f9a417ec42c68965001ba00`: zero linhas `sem mutante`; as condições mudadas têm mutante declarado, e 4643 e 5286 estão isentas com motivo (AR-1, AR-2: cada guarda tem teste que cai sem ela, conferido pelas mortes acima).

## Critério → teste → resultado
| Critério (desenho 3b, brief 859) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Parecer gravado em clone da área publica com autoria | `PublicarDeClone.test_publicar_parecer_gravado_em_clone_passa` | registro na pasta de controle com a `raiz` do clone | passa; cai na base |
| Clone fora da área, aninhado, worktree alheia, sem `origin` ou de outro `origin`: sem autoria | `AutoriaDoClone.*`, `test_autoria_clone_aninhado_ou_worktree_alheia_nao_grava`, `..._origin_ambiguo_nao_grava`, `..._config_com_forma_do_git_nao_grava` | área, origin estrito (A4), config ambígua | passa; mortos por M3, M21, M22 |
| A1: registro rastreado pelo git, de outro clone ou da cópia fora da área não vale | `test_publicar_ignora_autoria_do_proprio_clone`, `test_publicar_registro_de_outro_clone_recusa`, `PublicarForaDaAreaOuRastreado.*` | registro no clone, rastreado, por link | passa; cai na base |
| A2: âncora em `pwd.getpwuid`, não no `HOME` | `test_publicar_casa_trocada_no_ambiente_recusa`, `test_paridade_com_a_casa_trocada_no_ambiente` | `HOME` trocado | passa; cai na base |
| A6: parecer ilegível sem autoria | `test_autoria_clone_parecer_nao_utf8_nao_grava` | não UTF-8 | passa; cai na base |
| C6: `cp -r`, `rsync -a` e `mv` para a pasta de controle barrados; cópia legítima livre | `test_autoria_da_pasta_de_controle_a_mao_barrada`, `test_mv_para_a_pasta_de_controle_barrado_so_no_destino`, `test_copia_legitima_com_a_area_montada_segue_livre` | origem do `mv` livre, destino barrado | passa; M20, M31, M32 |
| Pasta de controle por link recusa gravação e leitura | `test_autoria_pasta_de_controle_por_link_nao_grava`, `test_publicar_pasta_de_controle_por_link_com_registro_forjado_recusa` | `O_NOFOLLOW`, link para registro forjado | passa; M19 |
| Papel e texto superado recusam | `test_publicar_clone_papel_errado_recusa`, `PublicarDeVariasRaizes.*` | papel gravado "qa", último registro entre as raízes | passa; cai na base |
| Sessão do Forge: raiz, worktree, Bash e sem `agent_id` seguem sem registro | `test_autoria_sessao_do_forge_*`, `test_pretooluse_*` | nenhuma linha em `autoria.jsonl` da raiz | passa (guarda herdada; M1, M2, M6, M44 a M46) |
| N8: clone do Forge no `.forge/wt` de pasta qualquer com `versao` não é área de projeto, em paridade hook e forge-check | `test_paridade_area_e_pasta_de_controle` (N8 e `com_versao`) | manifesto no disco ou no HEAD, `.forge/versao` próprio | passa; M23, M24, M48 a M54 |

Sem acessibilidade nem E2E (mudança de hook e CLI). Segurança é parecer próprio (`R-SEGURANCA`); este parecer não a declara. A D-4 da ADR 0019 (`afrouxa-regra`) e o rótulo são decisão do dono, fora do portão do QA.
