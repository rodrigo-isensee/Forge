---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-espera-pronto
commit: e0579ebbc49081d99ce23b100fa01b47f796c4cf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1648, FECHAR-DRYRUN-ESPERA-PRONTO)

Etapa E1.3238, revalidação da volta E1.3244. Base `develop` em 477548e93f4a9d0f53cf3dabe0601f1dac579726; 1.ª rodada no head ed34ec998bd3d2ac3e7b35247d6fc874e5cee174 (reprovado: A1 e A2 bloqueantes, A3 recomendado); esta rodada no head e0579ebbc49081d99ce23b100fa01b47f796c4cf.

## Sondas

## Parecer
Aprovado. Delta lido (`forge-check parecer delta docs/reviews/v049-fechar-dryrun-espera-pronto.md`, intervalo ed34ec998bd3d2ac3e7b35247d6fc874e5cee174..e0579ebbc49081d99ce23b100fa01b47f796c4cf, `revalida: sim`): `bin/forge-fechar`, `tests/test_fechar_dryrun_pronto.py` e `tests/mutantes/v049-fechar-dryrun-espera-pronto.json`.

- A1 resolvido: a linha do plano (`bin/forge-fechar:2337`) cita a espera da catraca do pronto e a do estado de merge, até `--espera` cada, e o teto de 3x com rascunho; confere com o código do passo 6 (`esperar_catraca_do_pronto` só com `pre_rascunho=true`, `esperar_merge_liberado` sempre, depois do `checks_do_head_verdes` com o prazo do passo 4). Sem rascunho, 2x, e o texto restringe o 3x ao rascunho.
- A2 resolvido: o cabeçalho (`bin/forge-fechar:16-17`) diz o mesmo; os testes fixam o 3x e afirmam a ausência do "2x --espera" no plano e no cabeçalho.
- A3 resolvido: a linha do pronto sai só com `automatico=0`; com `--disparo`, o plano diz que o rascunho para no passo 6 sem virar pronto (RB3), como no código (`bin/forge-fechar:2969`). A guarda nova (`bin/forge-fechar:2336`, que separa o `--disparo`) tem mutante declarado em `tests/mutantes/v049-fechar-dryrun-espera-pronto.json` e teste de comportamento do ramo (`test_dry_run_com_disparo_diz_que_o_rascunho_para`, que roda o script com `--disparo --dry-run`).

Verificação local: `python3 -m unittest tests.test_fechar_dryrun_pronto` na cópia, 4 testes OK. O `forge-mutante` da spec recusou rodar localmente pela carga da máquina (semáforo acima do teto); cito o check `mutação (specs do diff) (tests/mutantes/v049-fechar-dryrun-espera-pronto.json)` verde no CI do head.

Checklist no delta: escopo igual ao do item (só texto do plano e do cabeçalho, mais a guarda do `--disparo`); 6 linhas de código em `bin/forge-fechar` no item, dentro do H1; commit em Conventional Commits em português, citando a volta e os achados.

- ci: e0579ebbc49081d99ce23b100fa01b47f796c4cf verde
`gh pr checks 1648` no head: suíte 10/10, instalação, mutação das specs do diff, teto de pulados, catraca e conferência verdes; só `bateria (espera parecer)` pendente, que espera os pareceres.
