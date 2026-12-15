---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-limpa-wt-ao-fechar
commit: b8b056184d7c11a61ed3a15590db6598b27214a0
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-14
---
# Review de devops: v049 (PR 1485, o atalho dos projetos limpa .forge/wt ao fechar, E1.2162)

- ci: b8b056184d7c11a61ed3a15590db6598b27214a0 verde

## Achados

## Detalhes
Aprovado. O diff do código (`scripts/jarvis`, `bin/forge-testes`, `README.md`, `changelog.d/`, testes e specs de mutante) não toca `.github/`, `Dockerfile*`, `compose*` nem IaC; o gatilho de devops é o atalho de abertura e fechamento da sessão, que roda fora do sandbox. Os commits depois do `Revisar-sha` mudam só `docs/reviews/` e `docs/security/` (`git diff --stat b8b0561 HEAD`).

- Teto de tempo: `scripts/jarvis` roda `timeout "$teto_limpeza" python3 -I bin/forge-copia varrer --apagar`; `FORGE_LIMPEZA_TETO` é validado antes de abrir o claude (inteiro de 1 a 300, padrão 300; fora disso sai com 2 e nada é feito). Estouro vira rc 124 e uma linha de aviso. A ferramenta não lê o stdin (sem `input(`), então o `timeout` fora do grupo do terminal não causa parada por SIGTTIN. O `-I` não quebra o import irmão (`forge_disco`), porque a `forge-copia` põe a própria pasta no `sys.path` (`bin/forge-copia:78`); rodei a varredura nessa forma.
- Código de saída: todo fim passa por `fechar "$rc"`, que faz `limpar_ao_fechar || true; exit "$1"`. A falha da limpeza (rc 124 ou outro) só vira aviso, nunca o código da sessão. Nos dois caminhos (`--sem-tmux`, em que o `exec claude` virou `claude || rc=$?`, e o laço do tmux, nas saídas normal e de teto de quedas) o código do claude é preservado; o laço de reabertura por queda segue igual. Os 13 testes de `tests.test_jarvis_limpa_wt` passam aqui.
- Desligamento: `FORGE_LIMPEZA=0` pula a função; valor fora de 0 e 1 recusa com 2 antes de abrir. O valor validado atravessa o `exec tmux new-session` por `env FORGE_LIMPEZA=... FORGE_LIMPEZA_TETO=...`.
- Efeito em disco: só `<projeto>/.forge/wt`, e só se `.forge/config.json` existe, não há `.claude-plugin`, `.forge` e `.forge/wt` são pastas de verdade (nunca link) e a raiz do git é a pasta física atual. A ferramenta é a do plugin (`$raiz/bin/forge-copia`, não a do projeto nem a do PATH), que recusa cópia suja, com commit fora do remoto, de outro repositório ou de agente vigente. Saída em `${XDG_STATE_HOME:-~/.local/state}/forge/limpeza-ao-fechar-<projeto>.log`, um arquivo por projeto, sobrescrito a cada fechamento (não cresce). A limpeza é uma passada, sem processo residente.
- Custo e CI: sem workflow novo e sem serviço; zero dinheiro (`R-CUSTO`). O CI do `Revisar-sha` (run da CI, suíte 10/10, bateria, instalação, catraca) concluiu em sucesso. O run do head atual (89684ef4, só parecer) ainda corria na leitura e não altera o código. O `shellcheck scripts/jarvis` sai sem aviso. `actionlint` e `zizmor` não se aplicam (nenhum workflow no diff).

## Custo e rollback
Zero minuto de CI novo além dos testes existentes (`test_jarvis_limpa_wt` entra no mapa de `bin/forge-testes`). Volta: reverter o commit, ou, sem reverter, `FORGE_LIMPEZA=0` no ambiente do atalho; a limpeza só apaga cópia que a `forge-copia` já considera sem uso, e o que ficar sem ser apagado a próxima passada ou a varredura manual (`forge-copia varrer`) resolve.
