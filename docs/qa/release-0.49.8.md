---
tipo: qa
contrato: 1
pedido: release-0.49.8
branch: melhoria/v049-release-0498c
commit: c5e93e88d725d684c525dd7fcc104a82a2c4f5e2
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: release-0.49.8 (revalidação por delta no c5e93e88, E2.7)

- ci: c5e93e88d725d684c525dd7fcc104a82a2c4f5e2 verde

CI de referência: PR 1482, run `CI` do `c5e93e88` (id 49300553260, evento pull_request) concluído `success`, com `Catraca` e `Obsoletas` também `success` no mesmo sha (`gh run list --commit c5e93e88…`). No head do PR (2c3b22e5, só o parecer de devops por cima) o `gh pr checks 1482` mostra todos `pass` (suíte 10/10, `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `catraca`, `catraca (conferência)`, `instalação (python 3.14)`, `árvore já provada na develop`), com `teto de pulados (python 3.12)` ainda `pending` na hora da leitura (o do `c5e93e88` já terminou verde). A suíte inteira não foi rodada aqui (R-QA).

Parecer anterior da leva: `docs/qa/release-0.49.8.md` na `melhoria/v049-release-0498b`, aprovado no `cd68a8f9` (escopo completo, CA-1 a CA-10). Este revalida só o intervalo `cd68a8f9..c5e93e88`: 25 junções de PR da develop (os itens #1450 a #1479 ainda não cobertos, mais #1454 e #1460), o anexo de 24 fragmentos ao `CHANGELOG.md` (marca nova, sem código e sem mudar a versão) e o parecer de devops. `forge-check parecer delta` marca o parecer anterior como desatualizado (`changelog.d/v049-abrir-pr-teste-renomeado.md` mudou, do domínio do QA), o que é esperado: é a razão desta revalidação.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 versão e CHANGELOG batem | CT-11: `plugin.json` e `dev/.claude-plugin/plugin.json` seguem em 0.49.8 (o delta não os toca); seção `[0.49.8]` passa de 23 para 47 entradas, +24 linhas no diff = os 24 fragmentos; `changelog.d/` só com o `README.md`; `test_conferir_release` 17 testes OK | fragmento sobrando ou perdido; versão divergente | passou |
| CA-2 cada item com parecer aprovado e sem bug alto aberto | CT-12: as 25 junções do delta têm parecer de QA no próprio PR (`docs/qa/v049.md` na ponta do PR ou arquivo `docs/qa/v049-<item>.md`), todos `parecer: aprovado`; `docs/qa/bugs/` sem arquivo novo no delta | item sem parecer; bug aberto | passou |
| CA-3 a leva não afrouxa regra por soma de PRs | CT-13: `git diff origin/main..HEAD -- tests/catraca.py tests/config.json` vazio; o delta não toca `hooks/`, `.githooks/` nem `tests/catraca.py`; o `ci.yml` mudou (#1454, passo Publicações) e fica com o parecer de devops | regra afrouxada sem destaque | passou |
| CA-4 hook `conformidade` sem contradição entre os três PRs | CT-14: `hooks/conformidade.py` fora do delta; o parecer anterior vale | n/a | passou (sem mudança) |
| CA-5 `forge-fechar` (espera de parecer, trava, passo 6) | CT-15: o delta muda `bin/forge-fechar` (aviso do `--promover --dry-run`, linha `registro:` do passo 6); `test_fechar_promover_dryrun` 18 OK; as specs `v049-promover-dryrun-controle` e `v049-fechar-diz-pronto` cobertas (`--cobertura`) | aviso sem caminho de controle; linha sem número do PR | passou |
| CA-7 forge-check entrega e brief | CT-16: sem mudança de `bin/forge-check` no delta | n/a | passou (sem mudança) |
| CA-8 medida e teste de máquina | CT-17: `test_forge_tamanho` 74, `test_forge_erros` 64, `test_ritmo` 39, `test_contador_gitlab` 9, `test_testes_tocados` 226 (1 pulado, o mesmo do CI), `test_forge_abrir_pr` 55, `test_modelos_parecer_avisos_2` 6, `test_ci_workflow` 47 (o `ci.yml` mudou), todos OK na cópia limpa do head | item `.` recusado como pasta; aviso a 90% do teto exclusivo; id de mensagem vazio não é duplicata | passou |
| CA-9 specs de mutante editadas não perdem a guarda | CT-18: 11 specs antigas editadas no delta (`heredoc-donos`, `v0457-testes-mapa` e `-2`, `v048-abrir-pr-rotulo-depois`, `v048-afetados-catraca-custo-3`, `v048-contador-por-dia` e `-2`, `v049-catraca-publicacoes-ci-a1`, `v049-ritmo-aviso-limite-2` e `-3`, `v049-teste-todo-modulo-prazo`); `forge-mutante --conferir --base cd68a8f9`: "o trecho de cada spec do diff está no lugar"; `--cobertura --base cd68a8f9`: nenhuma condição `sem mutante`, as isentas com justificativa | spec enfraquecida; guarda sem mutante | passou |
| CA-11 (novo) guardas novas do delta têm mutante que morre | CT-19: seis mutantes à mão, um por classe de guarda (abaixo); todos morreram | guarda sem teste que a prove | passou |

Casos de abuso de segurança, E2E e acessibilidade: não há tela nem API de produto na leva (fábrica de linha de comando e CI); os itens com gatilho de segurança tiveram os casos de abuso no próprio PR e o parecer de segurança da revalidação (E2.9) lê o mesmo delta.

## Vermelho antes do verde
Os testes novos de regra do delta foram vistos falhando sem a implementação nos pareceres dos PRs de origem. Nesta passada não rerrodei o `forge-testes --vermelho`; a prova por mutação abaixo mostra que os testes caem sem a guarda.

## Mutação no diff
`bin/forge-mutante --processos 2 --log` sobre as 20 specs novas do delta recusou antes de rodar: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado` (rc 2). Não contornei: troquei à mão, numa cópia limpa do head (`git clone --no-hardlinks`, mutante aplicado e desfeito em arquivo da cópia, nunca na árvore do autor), um mutante por classe de guarda do delta, com o controle verde antes. Todos morreram (`FAILED`, rc 1):
- `bin/forge_erros.py`: limiar do aviso `> AVISO_DO_TETO` trocado por `>=`; cai `test_limiar_de_90_por_cento_e_exclusivo`.
- `bin/forge-ritmo`: a conferência `and ident` retirada; cai `test_id_vazio_nao_e_duplicata`.
- `bin/forge_tamanho.py` (linha 208): `not base or` retirado; caem `test_glob_ou_pasta_recusa_sem_comparar` e `test_ponto_de_frase_sai_e_o_ponto_que_e_pasta_fica`.
- `bin/forge-mutante`: a guarda `registro == PRAZO_ESTOURADO` trocada por `False`; cai `test_teste_que_estoura_o_prazo_sai_2_sem_veredito`.
- `bin/forge-contador`: a condição da junção do GitLab trocada por `False`; cai `test_juncao_gitlab_e_pr_github_no_mesmo_dia_contam_dois`.
- `bin/forge-testes`: o filtro `TOCA_AS_VARREDURAS` trocado por `not caminhos`; caem 2 testes de `VarredurasNoPlano`.
As demais specs do delta (cerca de 100 mutantes declarados) ficam para a rodada do `forge-mutante` quando a carga baixar, e a diária cobre a fatia do dia; a conferência do trecho (`--conferir`) e a cobertura (`--cobertura`) já saíram limpas.

## Janela de carga
`cpu.max` do cgroup 400000/100000 (4 CPUs); o `cpu.pressure` não existe neste kernel (usei `cpu.stat`). Início 14:06:19 UTC: `usage_usec 24992508916`, `nr_throttled 52033`, `throttled_usec 8745404386`. Fim 14:11:53 UTC: `usage_usec 26243072407`, `nr_throttled 53868`, `throttled_usec 8810687707`. Houve estrangulamento na janela (1.835 períodos, cerca de 65 s) com `load1` entre 14 e 18, e todos os módulos rodados passaram, o mais lento (`test_testes_tocados`) em 116 s.

## Achados
- A1 (recomendado) tests/apoio_carga_dirigida.py:30 · herdado do parecer anterior, ainda aberto: o filtro `k != 'PYTHONPATH'` do ambiente do carregamento dirigido não tem mutante declarado (o #1461 mexeu na linha vizinha, não nesta); declarar um com o teste de `tests/test_ambiente_git.py` (ModoDirigido).
