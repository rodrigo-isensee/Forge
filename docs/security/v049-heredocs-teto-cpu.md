---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-heredocs-teto-cpu
commit: a6a1ee3f123051ff9d503326d5442ed598923cb7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049-heredocs-teto-cpu (E1.3277, PR 1650), volta 1

Gatilhos: controle do Forge (hooks conformidade e parecer), analisador de comando (heredocs, comentários).

Delta lido (`forge-check parecer delta`, `ceb3336..a6a1ee3`): no domínio, só `hooks/conformidade.py:2301-2304` (docstring e a condição do filtro `alguma_regra_alcanca`); fora dele, o teste novo `test_so_forge_do_home_vale_fora_do_forge_como_no_laco` e os mutantes em `tests/mutantes/v049-heredocs-teto-cpu.json`, `-2.json` (de/para ajustados à condição nova) e `-3.json` (o novo, que tira o `or e["caminho"].startswith("~/")` de `hooks/conformidade.py:2304`). A rodada anterior fica no git (`cb07cf58d`). CI do PR verde (28 checks, suíte 1-10/10, mutação das seis specs do diff, instalação); só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam este parecer e o rótulo do dono.

## Sondas

## Detalhe dos achados
**A1 (recomendado, rodada anterior): corrigido.** `hooks/conformidade.py:2303-2304` mantém no filtro a regra `so_forge` de `~/` fora do Forge, espelhando o laço (`:2263-2266`). Provas: `latente.py` (política + `~/.sonda/` `so_forge`, raiz sem manifesto, tech-lead) devolve `R-CONFORMIDADE ... sonda: ~/.sonda/` na develop (`972c636`) e no head novo; no head antigo (`ceb3336`), `None`. Teste novo: 6 testes OK local; o mutante novo de `tests/mutantes/v049-heredocs-teto-cpu-3.json` (a guarda de `:2304`) é morto por ele no CI (job de mutação verde).

**Outras formas de regra (filtro contra laço), sem achado.** Sonda `formas_isolada.py`: a política real mais UMA regra sintética por vez, 34 formas × `quem` vazio/não vazio × `so_forge` sim/não (136 políticas): `*`, `*/`, `*/s/`, `*.md`, `a*/`, `a/*/b/`, `a/*/b.md`, `a/b*`, `a*b/`, `~/*`, `~/*/`, `~/.s*/`, `~/.s/*/d/`, `~/.s/`, `~/.s/f.md`, `~/.s`, `/abs/`, `/abs/f.md`, `/`, `./a/`, `a//`, `a/b/`, `a/b.md`, `a`, `.forge/ordens/`, `~/`, `~`, `~x/`, `a/../b/`, `a/./b/`, `~/.forge-contrib/x/`, `~/.forge-contrib/*/y/`, `q/r/`, `~/.claude/z/`; caminhos gerados de cada uma (troca do `*`, 11 sufixos, `..`) em 7 bases (raiz, home, link `~/.forge-contrib` para fora, cópia principal, repositório alheio, pasta qualquer, `~/.claude`) e no absoluto; Forge sim/não, 3 papéis. Head novo: 144408 decisões, 19611 barradas, 0 divergências. Controle: no head antigo a mesma sonda dá 1068 divergências, todas das formas `~/` com `so_forge` (a família do A1), e nenhuma de outra forma. Por análise: a âncora (texto antes do 1.º `*`, sem a barra) é prefixo de todo `rel` que `casa` aceita, e âncora vazia (`*` no começo) torna o filtro sempre verdadeiro; regra absoluta (`/abs/`) não casa nem pelo laço (`rel` nunca começa por `/`, `posix` normalizado nunca tem `//`), então os dois concordam; trecho com `*` é literal nos dois lados; `rstrip("/")` só alarga o filtro. A 1.ª versão desta sonda (`formas_diff.py`, todas as formas juntas numa política) não acusava o A1 no head antigo, porque a gêmea sem `so_forge` de mesma âncora o mascarava; por isso a sonda isolada.

**Reconferido sem achado:** `filtro_diff.py` no head novo: 2777 caminhos, 88864 decisões, 34181 barradas, 0 divergências. `corpus_diff.py`, hook inteiro em subprocesso, develop (`972c636`) contra o head novo: 3672 decisões, 2482 barradas na develop, 0 divergências de rc e de mensagem. O resto do diff não mudou desde `ceb3336` (caches, estado por decisão, `nome_do_caminho`, `pastas_do_curinga`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta e sondas locais na biblioteca padrão (scratchpad da sessão, `v049-seguranca/latente.py`, `filtro_diff.py`, `corpus_diff.py`, `formas_isolada.py`); varreduras de segredos e de dependências não se aplicam (sem dependência nem segredo novo).
