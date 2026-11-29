---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-links-auxiliares
commit: f97b65ec04bbd22f771c77829f168ef51ba04438
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.335), PR #1008, 1ª rodada no f97b65ec

FECHAR-LINKS-DOS-AUXILIARES (C1 da segurança do #983). Base `1bc336800b4f`; um commit (`f97b65ec0`), +6/-3 em `bin/forge-fechar`, dentro do teto H1, um comportamento só.

## Leitura
- `bin/forge-fechar:368`: `raiz_do_script` sai de `${eu%/*}/..`, e `$eu` é o arquivo real que o laço de `bin/forge-fechar:246-251` (FECHAR-USA-FORGE-CHECK-DA-ARVORE) já calculou seguindo o link; é a mesma pasta real, calculada uma vez e usada antes do `cd` para a raiz do git (linha 373), então o cwd da branch não entra.
- `bin/forge-fechar:369`, `:371`, `:960`: catraca, promover-homolog (o falso `promover_teste` continua só com `FORGE_FECHAR_TESTE=1`) e o `forge-copia` do `--limpar` passam pela raiz real. O único `BASH_SOURCE[0]` que sobra é o `--help` (linha 136), que lê o texto pelo link e não executa auxiliar.
- `tests/mutantes/z075-fechar-promovivel.json` M3 realinhado: o `para` continua trocando o promover pelo `scripts/` relativo ao cwd da branch, o mesmo alvo da guarda FF-1/C-2; o mutante morre no `test_1c`.
- Testes: os falsos ao lado do link gravam marca no `ESTADO` se rodarem; os três testes afirmam a ausência da marca e o efeito real (linha do promover real no `--dry-run`, rc=0 sem o aviso da catraca, clone apagado pelo `forge-copia` real). Subprocesso com o `env` do fixture, auxiliares chamados com `python3 -I` pelo script.
- Changelog em `changelog.d/v048-fechar-links-auxiliares.md`; commit em Conventional Commits.

## Verificadores
- Testes afetados (rodados nesta cópia): `AuxiliaresPeloLink` (2), `LimparPeloLink` (1) e `tests.test_fechar.Fechar.test_1c_usa_o_script_do_diretorio_do_fechar_e_nao_o_do_cwd`: `Ran 4 tests ... OK`.
- `bin/forge-mutante --processos 1 tests/mutantes/v048-fechar-links-auxiliares.json`: M1 (`:368`), M2 (`:369`), M3 (`:371`), M4 (`:960`) morreram; `--ids M3 tests/mutantes/z075-fechar-promovivel.json`: M3 (`:371`) morreu.
- Runs do head: 46253669594 (CI) e 46253669536 (Catraca) do `f97b65ec`, todos os jobs `success`.
- ci: f97b65ec04bbd22f771c77829f168ef51ba04438 verde

## Parecer
Aprovado. Faz o que a C1 pede, sem escopo a mais; a pasta real é a do laço existente, sem segundo cálculo; cada linha mudada tem mutante que morre por teste de comportamento. Sem achados.
