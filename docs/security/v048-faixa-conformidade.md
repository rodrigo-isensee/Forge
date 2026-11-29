---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-faixa-conformidade
commit: 82868c68f774bd8dca26f59ee0c55a1d682dd0d1
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (HOOK-PROPRIA-COPIA, PR 1011, 1ª rodada, E14.355)

Gatilhos: hook de controle (R-CONFORMIDADE), guarda de escrita do time, `hooks/conformidade.py` protegido.

Alvo: `hooks/conformidade.py:4909-4914` (a guarda em `principal`) e `:4933-4950` (`fora_da_propria_copia`), 10 fixtures `propria-copia-*`, `tests/test_conformidade_pareceres.py` (`PropriaCopia`), 6 mutantes. Referência: o cartão de `docs/security/hook-propria-copia-sandbox.md` (branch `melhoria/v048-hook-propria-copia-sandbox`), que pede a recusa na cópia "cujo nome não termina em `-<papel>`".

O que fecha (provado pelas sondas da tabela abaixo e pelas fixtures): raiz pelo caminho com `..` (fixture `raiz-relativo`), ligação simbólica da própria cópia para a raiz, ligação pendente para a raiz, ligação na raiz para a cópia alheia, `~` para a cópia alheia, MultiEdit na raiz, `agent_type` ausente (papel `None`, cópia alheia recusa). O `agent_id` ausente libera por desenho: é a sessão principal (o campo vem do harness, o subagente não o tira). A guarda fica antes do desvio por `com_lista`, logo vale para todo papel.

## Achados
- A1 (bloqueante) hooks/conformidade.py:4946 · A regex aceita `-<papel>` em qualquer ponto do nome, não só no fim: a cópia do qa de uma branch com `-tech-lead-` no nome (`v1-tech-lead-fix-qa-engineer`) é gravável pelo tech-lead (S1). Ancorar no fim: `-<papel>` seguido só dos sufixos do forge-copia.
- A2 (recomendado) tests/hooks/conformidade/propria-copia-raiz-relativo-bloqueia.json:1 · Falta no corpus o caso de abuso do cartão "Write pela ligação simbólica wt/minha/link -> <raiz> recusa" e o do A1; o comportamento da ligação está certo (sonda), mas nenhum teste nem mutante o segura.
- A3 (recomendado) hooks/conformidade.py:4945 · `agent_type` vazio ou `forge:` dá papel vazio e a regex casa qualquer nome com `--` (cópia `v1--qa-engineer` liberada, S2); papel vazio deve valer como nenhuma cópia, como o `None`.

## Sondas
- S1 · Write em `{tmp}/home/.forge-contrib/wt/v1-tech-lead-fix-qa-engineer/hooks/x.py` (clone com .git), agent_type forge:tech-lead, agent_id a1, cwd wt/v1-tech-lead · espera: recusa (2) · obtido: libera (0)

## Detalhe dos achados
**A1.** Evidência: `hooks/conformidade.py:4946`, `rf"(?:^|-){re.escape(papel)}(?:-|$)"` com `re.search`. O nome da cópia é `<branch-sem-prefixo>-<papel>` com `-2`, `-3`... e `-d2` (`bin/forge-copia:97-100`, `nome_unico`), logo o papel do dono é o último token antes dos sufixos; o meio do nome vem da branch e é texto livre. Na árvore de cópias desta máquina já há nome de branch com papel no meio (`v048-jarvis-descricao-rotulo-tech-lead`, `v048-faixa-jarvis-md-security-engineer`). Caminho de ataque: o subagente que erra a pasta ou é induzido por texto injetado (o mesmo agente do cartão) grava na cópia de outro papel cuja branch cita o papel dele; o efeito é o mesmo de S4 do cartão (trabalho alheio corrompido, entrega numa branch que ninguém revisou). O brief pede que "cópia com nome forjado" não abra escrita na cópia de outro papel, e o cartão diz "termina em". Severidade: média. Correção mínima: ancorar no fim, `rf"(?:^|-){re.escape(papel)}(?:-d?\d+)*$"` com `re.search`, cobrindo os nomes de `nome_unico` (`-2`, `-d2`, `-4-d2`); se o dono quiser manter sufixos manuais (há `release-0-48-0-tech-lead-3-dev` na árvore), enumerar o sufixo aceito em vez de abrir o token. Fixture nova `propria-copia-papel-no-meio-bloqueia` com S1 e um mutante que troque o `$` por `(?:-|$)`. Esforço P. Dono: `tech-lead`.

**A2.** O cartão lista cinco casos de abuso: S1 e S4 recusam (fixtures `raiz-write`, `alheia-*`), S7 libera (`propria-write-libera`), "outro papel" recusa (`alheia-*`), ligação simbólica recusa: este sem fixture. Sonda local: ligação `wt/v1-tech-lead/link -> proj`, Write em `link/hooks/x.py`, rc=2 "raiz da sessão". Correção mínima: fixture `propria-copia-link-raiz-bloqueia` (o arnês `links` monta só dentro de `proj`; a ligação na raiz para a cópia alheia, que também recusa, serve igual) e mantém o mínimo do teste em dia. Esforço P. Dono: `tech-lead`.

**A3.** Evidência: `hooks/conformidade.py:4945`; `str("").rpartition(":")[2]` é `""` e a regex vira `(?:^|-)(?:-|$)`. Caminho realista fraco (o harness manda `agent_type` com o nome do agente), por isso recomendado. Correção mínima: `if not papel or papel == "None": return f"cópia de outro agente ..."` antes do `re.search`, ou tratar `agent_type` falso como `None`. Esforço P. Dono: `tech-lead`.

Outras sondas (locais, arnês `Fixture.montar` e `rodar` de `tests/test_hooks.py`, base a fixture `raiz-relativo`): ligação na própria para a raiz, 2; ligação pendente da própria para `proj/novo.py`, 2; ligação na raiz para a cópia alheia, 2; `~/.forge-contrib/wt/v1-qa-engineer/...`, 2; MultiEdit na raiz, 2; sem `agent_type` na cópia alheia, 2; sem `agent_id` na raiz, 0 (sessão principal, por desenho); própria cópia, 0; pasta de saída sem `.git`, 0. Teste novo rodado: `python3 -m unittest tests.test_conformidade_pareceres.PropriaCopia`, OK.

Limites declarados e conferidos, sem achado: o Bash (`mkdir`/`ln` criam pasta com `.git` ou ligação; o cartão já o deixa ao sandbox e ao `docs/hooks.md`), dois agentes do mesmo papel entre si, o `.git/` da raiz no `denyWrite` (decisão do dono).

- ci: 82868c68f774bd8dca26f59ee0c55a1d682dd0d1 pendente na escrita (8 jobs verdes, suíte 3.12 e bateria 3.14 em andamento); o veredito não depende dele.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura, o arnês de testes do próprio repositório e o teste novo; `gitleaks`, `zizmor`, `actionlint` e Semgrep ausentes do PATH (lacuna; sem segredo nem workflow no diff).
