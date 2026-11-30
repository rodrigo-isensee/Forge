---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.2
branch: melhoria/marca-0.48.2
commit: c0bd2930967cfa5420ce940934e0f3b6d32ffc70
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: release-0.48.2 (leva da 0.48.2 contra a main, PR 1023, E2.4)

Escopo: `git diff origin/main..c0bd2930` (main em 32ad0b72, 0.48.1), 183 arquivos. Os 21 merges da develop desde a marca da 0.48.1 (`git log --merges --first-parent origin/main..3f8d2794`): 997, 998, 1001, 999, 995, 996, 1000, 1007, 1002, 1004, 1005, 1008, 1010, 1009, 1012, 1014, 1013, 988, 1017, 1016, 1018, cada um com os três pareceres na própria branch. A marca (c0bd2930) só troca `version` de `.claude-plugin/plugin.json:3` e `dev/.claude-plugin/plugin.json` para 0.48.2, junta 21 fragmentos no `CHANGELOG.md` (22 itens: o do selo-ej34 tem dois) e apaga os fragmentos; `bin/forge-changelog conferir-release`: sem fragmentos pendentes; `tests.test_changelog`: OK.

Leitura de segurança da leva (controles e regras, não reaberta item a item): `hooks/conformidade.py:316` aperta (lista de protocolos vazia mais `GIT_NO_LAZY_FETCH=1`, #995); `bin/forge-check` sem fsmonitor, ganchos nem filtros da pasta (#996) e o `scripts/jarvis-forge` com o status sem gancho nem submódulo (#988) fecham o git fora do sandbox; `hooks/parecer.py` só passa a recusar `--squash`/`--rebase` na develop e na homolog (#1009); `hooks/vigia.py:556` lê o papel gravado no SessionStart só para avisos (decisao nunca bloqueia), sem ganho para quem forjasse o papel (#1001). Nenhum workflow nem `.github/` muda; nenhuma linha nova com padrão de token ou chave. Nenhum PR abriu furo que outro não fechou: o A5 do #988 (submódulo) foi fechado no próprio PR antes do merge.

Gatilhos: hooks (`conformidade`, `parecer`, `pesado`, `vigia`, `decisao`), `bin/forge-check`, `scripts/jarvis-forge`, `tests/config.json` (invariantes), regras com ID (`R-FLUXO`, `R-LIMITES`/`R-CONTRIB`), ADR 0012 e 0018.

## Regras afrouxadas e a decisão do dono
Conferido pela linha do tempo do GitHub: os 9 rótulos `afrouxa-regra` foram postos pela conta dona; 1005 e 1010 não têm rótulo e não precisavam (só `hooks/pesado.py` e `agents/jarvis.md`, fora de `PROTEGIDOS`, `tests/catraca.py:48`), com a catraca verde no PR. A única invariante removida de `tests/config.json` é a do #1000. Nenhum PR sem rótulo nem marca afrouxou regra: os outros passaram a catraca sem pedir rótulo.

| PR | Afrouxa de fato | Decisão do dono |
|---|---|---|
| 995 | não (aperta; arquivo protegido) | autorização ampla 26/11 21:44 (`v0481.md:208`, "rótulos (só aperta e afrouxa)") |
| 996 | não (aperta; arquivo protegido) | idem (`v0481.md:208`) |
| 1000 | sim: `R-CONTRIB`, invariante trocada | 29/11 05:37, opção A (`v048.md:181`) |
| 1007 | sim: VV-3, isenção da linha de achado conferida | 29/11 06:03 item 2, volta do 988 (`v048.md:182`); a família confirmada em 29/11 11:33 (`v048.md:197`) |
| 1009 | sim: `R-FLUXO` e ADR 0012, develop e homolog por merge commit | 29/11 09:05 (`v048.md:193`) |
| 1012 | sim: opção C da M8, dois testes renomeados | ordem 27/11 16:23 (`v0481.md:235`) |
| 1013 | não (arquivo protegido; exceção de uma linha no mapa) | 29/11 10:21 e 10:23 (`v048.md:194`, `:196`) |
| 988 | não (seção "Regras afrouxadas" vazia) | ordem 28/11 21:44, O6 (`v048.md:180`) |
| 1017 | não (arquivo protegido) | 29/11 11:33 (`v048.md:197`) |
| 1005 (só título) | sim: `R-TETO`, vagas fixas trocadas pela carga e memória | 28/11 07:56 (`v048.md:165`) e ordem 28/11 21:44 item 7 (`v048.md:180`) |
| 1010 (só título) | sim: recomendação não explorável vira cartão | 28/11 11:47 C (`v0481.md:259`) |

Três decisões (995/996, 1010, 1012) estão em `docs/pedidos/v0481.md`, fora das duas fontes que o brief cita; valem pelo texto citado acima.

## Achados
- A1 (recomendado) tests/catraca.py:2015 · A promoção homolog→main herda o rótulo de PR mesclado da mesma conta (S-16); os rótulos de 1009, 1012, 1013 e 1017 vieram depois do #1000, que adia o rótulo do time até ROTULO-PELO-TIME-FERRAMENTA. No PR da main, o dono põe o rótulo ele mesmo e a lista acima vai no corpo.

## Detalhe dos achados
A1. Evidência: `tests/catraca.py:2015` (par `homolog`→`main` em `PROMOCOES`, herança S-16 do rótulo pela conta `dono` de `tests/config.json`); `docs/regras/R-LIMITES.md:54` (o time só aplica na develop e na homolog depois do merge de ROTULO-PELO-TIME-FERRAMENTA, que não está na leva); rótulos de 1009 e 1012 em 2026-11-29T13:13Z, 1013 em 14:20Z e 1017 em 16:10Z, todos depois do merge do #1000 (10:34Z), pela mesma conta usada pelo time. O Histórico do v048 não registra quem os pôs; as decisões de 29/11 09:05 e 10:23 dizem "rótulo do time", ao contrário do texto que entrou no #1000. Caminho: rótulo posto pelo time num PR da develop com arquivo protegido fica herdado pela catraca do PR da main, que passa sem o rótulo do próprio dono (é o A1 da segurança do #1000). Não é explorável aqui: o merge da main é só do dono (`R-MAIN`) e ele vê a lista. Severidade baixa. Correção mínima, sem código: no PR homolog→main (E3.1), o dono aplica o rótulo ele mesmo e o corpo traz a tabela acima (os 11 PRs, cada um com a decisão); e alinhar `R-LIMITES.md:54` às decisões de 09:05 e 10:23, ou registrar que esses rótulos foram do dono. Esforço P. Dono: `tech-lead` (corpo do PR da main) e Jarvis (registro; o texto da regra é decisão do dono, `R-DECISAO`). Sem outra volta neste PR, vira cartão pela decisão do dono de 28/11 11:47 C; não segura a marca.

## Riscos aceitos e ferramentas
Sem riscos aceitos. Revisão estática com git e a API do GitHub (linha do tempo dos rótulos, arquivos e corpo dos PRs). gitleaks, osv-scanner, semgrep, zizmor e actionlint fora do PATH (lacuna registrada; nenhum workflow mudou e a busca por padrões de segredo nas linhas novas deu 0). Suíte inteira não rodada aqui: vale o CI do PR 1023.

- ci: c0bd2930967cfa5420ce940934e0f3b6d32ffc70 verde
