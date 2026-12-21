---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-dryrun-espera-pronto
commit: e0579ebbc49081d99ce23b100fa01b47f796c4cf
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-21
---
# QA: v049 texto do forge-fechar --dry-run diz que espera o PR ficar pronto (PR 1648)

- ci: e0579ebbc49081d99ce23b100fa01b47f796c4cf verde
`gh pr checks 1648` no head e0579ebbc: suíte 3.12 partes 1 a 10, mutação (specs do diff e lista), instalação, teto de pulados, árvore já provada, catraca e conferência da catraca: pass; só `bateria (espera parecer)` pendente, que espera este parecer.

Escopo: o diff é só texto (duas linhas no cabeçalho e no plano do passo 6 de `bin/forge-fechar`, fragmento de changelog e `tests/test_fechar_dryrun_pronto.py`). A rodada real não muda: o `gh pr ready` e a espera da catraca já existiam (`esperar_catraca_do_pronto`, prazo de `--espera` contado do pronto), então "até 2x --espera" no plano descreve o código vigente.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Plano do `--dry-run` diz pronto, catraca de novo e espera do pronto, com o total 2x `--espera` | `test_dry_run_diz_pronto_catraca_de_novo_e_espera_do_pronto` | texto só entre `[6]` e `[7]`; valor derivado de `--espera 90` (180s) | passou |
| Cabeçalho do script diz o mesmo | `test_cabecalho_diz_o_mesmo` | só as 20 primeiras linhas | passou |
| Rodada real não imprime a frase nova | `test_rodada_real_imprime_o_passo_6_como_antes` | ausência fora do `--dry-run` | passou |
| Plano não promete mais o merge direto do rascunho | mesmo teste do plano (frase "vira pronto") | n/a | passou |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho 477548e93 --modulos test_fechar_dryrun_pronto` abre com `vermelho: base=477548e93f4a head=ed34ec998bd3 módulos=test_fechar_dryrun_pronto (restrito por --modulos)`; revertidos à base `bin/forge-fechar` e o changelog; dois testes `H=ok · B=falha · prova (asserção)` (plano e cabeçalho); o da rodada real `H=ok · B=ok · não prova (passa na base)`, esperado: é guarda de regressão do que não pode mudar (ausência), não prova de correção.
- Mutação: `bin/forge-mutante --cobertura --base 477548e93` lista só `texto sem mutante · bin/forge-fechar:2332` (a linha do plano que perdeu um trecho de texto, sem condição nem guarda); nenhuma condição Python mudou, logo não há mutante a declarar nem spec do pedido a rodar. A mutação das specs do diff passou no CI do head.
- Janela de carga (cgroup): a rodada local foi de 8 s (um módulo); `cpu.pressure` não existe neste cgroup e o `cpu.stat` (usage, throttled) não foi lido em par de início e fim. Rodada curta, sem teste de velocidade: o resultado não depende de carga e o parecer não faz afirmação de velocidade.
- Permissões e acessibilidade: não se aplicam (script de linha de comando, só texto).

## Revalidação do delta (ed34ec998 até e0579ebbc)
O delta do `forge-check parecer delta` traz `bin/forge-fechar`, o teste do pedido e a spec de mutantes.
- CI do head e0579ebbc: suíte 3.12 partes 1 a 10, mutação (specs do diff e lista), instalação, teto de pulados, catraca e conferência: pass; só `bateria (espera parecer)` pendente.
- Texto: 3x `--espera` com rascunho (270s com `--espera 90`); os testes do plano e do cabeçalho recusam o texto antigo de 2x. Com `--disparo`, `test_dry_run_com_disparo_diz_que_o_rascunho_para` exige a frase do RB3 e a ausência das frases do pronto. Passaram.
- Vermelho: `bin/forge-testes --vermelho ed34ec998 --modulos test_fechar_dryrun_pronto` (base=ed34ec998bd3 head=e0579ebbc490): três testes `H=ok · B=falha · prova (asserção)`; o da rodada real `não prova (passa na base)`, esperado (guarda de ausência).
- Mutação: `bin/forge-mutante --cobertura --base ed34ec998` diz `coberta · bin/forge-fechar:2336` pela spec do pedido (guarda do `--disparo` trocada por condição sempre verdadeira, morta pelo teste do `--disparo`). A rodada local recusou por carga (load1/nproc 1.00, teto 0.75; nada executado); vale o job `mutação (specs do diff)` do CI no mesmo sha, em pass.
- Janela de carga: `cpu.pressure` não existe; `cpu.stat` ao fim: 34863 períodos limitados de 145136. Rodada local curta (9 s), sem afirmação de velocidade.