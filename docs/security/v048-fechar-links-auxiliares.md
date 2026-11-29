---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-links-auxiliares
commit: f97b65ec04bbd22f771c77829f168ef51ba04438
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.337, PR #1008, FECHAR-LINKS-DOS-AUXILIARES, 1ª rodada)

1ª rodada no head `f97b65ec`, base `develop` (`1bc33680`). Diff: `bin/forge-fechar` (+6/-3), três testes em `tests/test_forge_fechar.py`, quatro mutantes novos e o M3 de `tests/mutantes/z075-fechar-promovivel.json` realinhado.

- ci: f97b65ec04bbd22f771c77829f168ef51ba04438 verde

## Gatilhos
Gatilhos: execução de script da fábrica com auxiliares escolhidos pelo caminho (C1 da segurança do #983), resolução de link simbólico.

## Achados

## Sondas

## Detalhe dos achados

**C1 do #983: fechado.** `bin/forge-fechar:368` calcula `raiz_do_script` uma vez a partir de `$eu`, que já é o arquivo real: o laço de `:246-251` segue a cadeia de links (relativos e absolutos) e `pwd -P` torna a pasta física. A catraca (`:369`), o promover-homolog (`:371`) e o forge-copia do `--limpar` (`:960`) saem dessa raiz. O único `BASH_SOURCE[0]` que resta (`:136`) só lê o texto da ajuda com `sed`, que segue o link até o mesmo arquivo, sem executar nada. Os demais auxiliares (`forge-check`, `forge-changelog`, `forge-contador`, `:269`, `:1567`, `:1618`, `:1674`, `:1691`) já saíam de `$eu`.

**Caminho de ataque que o PR fecha.** Quem consegue pôr um link `forge-fechar` numa pasta com `tests/catraca.py`, `scripts/promover-homolog.py` ou `bin/forge-copia` falsos ao lado (uma pasta do PATH, uma worktree de branch) fazia o script real rodar esses arquivos com `python3 -I`. Agora a pasta do link não conta. O destino do link continua escolhido por quem cria o link. Isso é inerente: quem cria o link já decide qual script roda, e o script não ganha privilégio com isso. Não é achado.

**Sondas locais (não provam bloqueante; ficam aqui).** Em `$TMPDIR`, com as linhas `:246-251` e `:368` do head: cadeia relativa `b/l2 -> ../a/l1 -> ../real/bin/forge-fechar` dá a raiz `real`; pasta `bin` ligada (`bindir -> real/bin`) dá a raiz `real`. Link em laço prende o `while` de `:247`, que já existia antes deste PR. É autoinfligido e não dá ganho a ninguém, então fica sem achado.

**Testes e mutação, refeitos por mim.** `AuxiliaresPeloLink` (2) e `LimparPeloLink` (1) passam localmente (3 testes, OK). Cada teste põe os três falsos ao lado do link e confere que a marca `falso_<nome>` não aparece. O `--limpar` também confere que o clone foi apagado pelo forge-copia real. `bin/forge-mutante tests/mutantes/v048-fechar-links-auxiliares.json` no `f97b65ec`: M1 a M4 morreram (`:368`, `:369`, `:371`, `:960`). O M3 realinhado do z075 continua guardando o FF-1/C-2: com `promover_teste` vazio, o promover vindo do `scripts/` relativo ao cwd da branch é o que o mutante injeta.

**Catraca e estática.** `tests/catraca.py` rc=0 local. `shellcheck -x bin/forge-fechar` rc=0.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: leitura do diff, sondas locais em `$TMPDIR`, os testes novos, a mutação e o shellcheck. Não estão no PATH: `gitleaks`, Semgrep CE, `osv-scanner`, `zizmor` e `actionlint`. Fica como lacuna. O diff não traz dependência, workflow nem segredo.
