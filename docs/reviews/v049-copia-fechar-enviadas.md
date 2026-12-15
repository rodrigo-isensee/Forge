---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-fechar-enviadas
commit: ebc7d3499fe9fb3a9d06514ebd1c85b655211eb2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049, o fechar dos atalhos soma o varrer --apagar --enviadas (PR #1513, COPIA-LEVE-DISCO C10b; E1.2345)

Revisor: instância do tech-lead diferente da autora, em cópia própria (`forge-copia clone --revisao`), no Revisar-sha `ebc7d349`, 1.ª rodada. Diff contra a base `23943406`: `scripts/jarvis`, `scripts/jarvis-forge`, README, fragmento em `changelog.d/`, duas specs novas em `tests/mutantes/`, a âncora realinhada em `tests/mutantes/v049-jarvis-limpa-wt-2.json` e os dois arquivos de teste.

## Achados
- A1 (recomendado) tests/test_jarvis_forge_limpeza.py:273 · A sobra aceita (6 ou 7 s num teto de 9 s, com o sono de 2,3 s) depende do arredondamento do SECONDS: com a máquina carregada e mais de 3 s reais no varrer --apagar, a sobra vira 5 e o teste cai sem defeito. Aceitar 5 a 7, aqui e em tests/test_jarvis_limpa_wt.py:296.
- A2 (recomendado) scripts/jarvis:129 · A sequência (varrer --apagar, corte pelo 124, sobra do teto, --enviadas) fica duplicada em scripts/jarvis-forge:123. São atalhos instalados à parte, então aceito; se um terceiro gatilho vier, extrair a regra para a própria forge-copia (um subcomando que faça os dois no mesmo teto).

## Parecer
**Aprovado.** A entrega faz o que o C10b e a D3 do dono (resposta 4b) pedem, sem mais: o fechar dos dois atalhos roda o `varrer --apagar` e, no que sobra do mesmo `FORGE_LIMPEZA_TETO`, o `varrer --apagar --enviadas`.

- **Critérios somados** (A1 do review do PR 1500): o `--apagar` roda primeiro e não usa rede, então o que hoje já sai continua saindo sem rede ou credencial; o `--enviadas` só acrescenta. O `--limpar` do `jarvis-forge` segue só com o `--apagar` (a guarda `[ "${1:-}" = --enviadas ]`).
- **Teto:** o `--apagar` cortado (124) encerra a limpeza; sem sobra, o `--enviadas` não roda, porque `timeout 0` não cortaria nada; com sobra, ele recebe só o resto. O rc fica em `|| rc=$?` nas duas chamadas, o aviso sai na tela e a sessão sai com o código do claude. Sob `set -euo pipefail`, as guardas `[ ... ] || return` não derrubam o script, e a função roda dentro do `{ ...; } || rc=$?`.
- **Vigente sem o modo** (`jarvis-forge`): o `grep -qF '"--enviadas"'` segue o padrão do `"varrer"` que já existia; o teste de contrato confere que a `bin/forge-copia` do repositório tem a string (`bin/forge-copia:991`), e a cópia falsa evita a string entre aspas no próprio código para não mascarar a conferência. No `jarvis` não há o que conferir: a ferramenta vem do mesmo plugin.
- **Âncora realinhada** em `tests/mutantes/v049-jarvis-limpa-wt-2.json`: o `de` antigo saiu da fonte; o novo mira a chamada do `--apagar` e mantém o sentido (tirar o `-I`).
- **Regras com ID e ADRs (leitura):** `R-FLUXO` e `R-VERIFY` sem desvio; a marca `[afrouxa-regra: ...]` está no título e o rótulo fica com o dono; o critério de reversão do PR é o da D3, com `git revert` do commit. Nomes e tamanho das funções: claros, cada função com um propósito.
- **Tamanho (H1):** 36 linhas de código nos dois scripts, dentro do teto; um comportamento só.
- **Commit:** um `feat(jarvis)` em português, com o motivo e a origem.

Ferramentas, citadas e não refeitas: shellcheck nos dois scripts sem aviso (rodei `shellcheck scripts/jarvis scripts/jarvis-forge`, rc 0); os testes do diff, `python3 -m unittest tests.test_jarvis_forge_limpeza tests.test_jarvis_limpa_wt` com o ambiente sem `PYTHONPATH`: `Ran 41 tests in 21.239s`, `OK`; os mutantes de `tests/mutantes/v049-copia-fechar-enviadas-2.json` pelo `bin/forge-mutante`: os 5 morreram (guardas de `scripts/jarvis` nas linhas 131, 132, 134 e 135). No CI, os três jobs `mutação (specs do diff)` estão verdes, e a segurança tem parecer próprio (`R-SEGURANCA`).

- ci: ebc7d3499fe9fb3a9d06514ebd1c85b655211eb2 verde
`gh pr checks 1513` no head `ebc7d349`: suíte 10/10, instalação, bateria (passos, verificações longas, python 3.14), mutação e catraca (conferência) em pass; só `bateria (espera parecer)` pendente, à espera dos pareceres.
