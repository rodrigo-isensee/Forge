---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-nova-deny-write
commit: cf3f1f00553b7751d8551fe76b25a023bdfbe604
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1631, VERSAO-NOVA-FORJADA-DERRUBA-VD3, PR-0a do desenho da versão)

Etapa E1.3188. Base `develop` em e21105d013b71202c366fe670874cb46f20ab7e2; head revisado cf3f1f00553b7751d8551fe76b25a023bdfbe604 (4 commits: a entrega e as voltas 1 e 2).

## Sondas

## Parecer
Aprovado. O PR só aperta: nenhuma regra protegida sai e o `templates/projeto/.claude/settings.json` em vigor fica intocado (a volta 1 desfez a mudança por commit novo, sem reescrever a história); as duas entradas do `denyWrite` vão ao dono como patch versionado.

Checklist (skill `engineering-practices`):
- Escopo: faz o que o cartão pede. `bin/forge-init` e `hooks/doutor.py` (`preparar_controle`) criam `.forge/run/versao-nova` (`{}`) e `.forge/run/abertura` (`null`) só quando faltam (`lexists`, `-e`/`-L`), para o runtime do sandbox não criar o marcador vazio 0444 quando o patch entrar. Migração dos projetos existentes fica para o PR-0b, declarado no corpo.
- Leitores: `ler_cache_versao` do doutor e `comparar_com_o_cache_do_projeto` do `forge-check` tratam `{}` como sem prova de atraso (`defasado` ausente leva a `ok`, ou ao aviso `versão não conferida` com a consulta desligada, o mesmo que hoje com o arquivo ausente e a verificação desligada). A `abertura` ainda não tem leitor no código: o contrato "`null` vale como ausente" na docstring de `preparar_controle` obriga o leitor que o desenho trouxer depois.
- Arquitetura e regras: `R-MAIN`, `R-VERIFY`, `R-NEUTRO` e `R-CUSTO` respeitados; fragmento em `changelog.d/`, `CHANGELOG.md` e versão intocados. ADR 0009 (sandbox): a trava segue o mesmo modelo do `v0479-sandbox-controle.patch`.
- Legibilidade: `deny_write_remendado` generaliza o `deny_write_do_forge` sem duplicar; o patch não aplicável reprova pela asserção do `git apply`, o que pega a deriva do settings do modelo.
- Segurança: a avaliação de fundo é do `security-engineer` (`R-SEGURANCA`); aqui só a leitura do código. O limite conhecido (renomear `.forge/run`) segue declarado em `docs/hooks.md` e no teste.
- Testes: as sondas S2 e S4 (escrita direta, caminho montado em tempo de execução, `os.path.join`, `rm` e recria, `mv` por cima) para os dois alvos, mais a troca do `versao-nova` pelo doutor com sessão aberta; o estrutural `test_modelo_com_o_patch_nega_a_prova_da_guarda_de_versao` não pula. Guardas do diff com mutante declarado em `tests/mutantes/v049-versao-nova-deny-write.json` (as duas entradas novas do doutor, as duas guardas "só se falta" do `forge-init` e a criação do `versao-nova` nele; a criação da `abertura` no `forge-init` morre pela mesma asserção de `test_forge_init_cria_os_arquivos_de_controle_antes_da_primeira_sessao`); o job de mutação das specs do diff está verde no CI.
- Tamanho (H1): 10 linhas de código (`bin/forge-init` 2, `hooks/doutor.py` 7, `bin/forge-testes` 1), dentro do teto.
- Commits: Conventional Commits em português, um por mudança, voltas identificadas.

Verificado por mim, sem rerrodar o SHA:
- `python3 -m unittest tests.test_sandbox_controle` na cópia: 16 testes OK, 2 pulados (bubblewrap sem namespace no sandbox do agente; no CI rodam e reprovam se não puderem).
- Mutante à mão no patch versionado (a linha `+ ".forge/run/versao-nova"` trocada por outro caminho): `tests.test_sandbox_controle.Estrutura` reprova (rc 1, failures=1). O mutante da `abertura` foi provado pelo autor na volta 2.

Voltas 1 e 2: a 1 tirou o settings em vigor da branch e mandou o trecho como patch; a 2 versionou a cópia do patch, trocou o pulo do estrutural pela aplicação em cópia temporária e pôs a linha no `MAPA` do `bin/forge-testes` (exigência do `MapaCobreOQueOsTestesLeem`). As duas fecham o que se propõem; o teto de pulados está verde no CI.

- ci: cf3f1f00553b7751d8551fe76b25a023bdfbe604 verde
`gh pr checks 1631` no head: todos os jobs concluídos e verdes (suíte 10/10 partes, instalação, mutação das specs do diff, teto de pulados, catraca e conferência), só `bateria (espera parecer)` pendente, que depende deste parecer.
