---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-atalho-base
commit: 357ddab3fb989661df97d9755319a7d98b6f32af
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049-copia-atalho-base (PR 1556, E1.2482)

- suíte: 357ddab3fb989661df97d9755319a7d98b6f32af rc=0 módulos=test_jarvis_base_abertura,test_jarvis_limpa_wt,test_jarvis_forge_limpeza,test_testes_tocados
Rodei os 4 módulos (305 testes, OK, 1 pulado herdado) no head `fa7a648f`, que não difere do `357ddab3` em `scripts/`, `bin/` nem `tests/` (só `docs/`). O run de CI do `357ddab3` foi cancelado pelo envio do parecer seguinte, e a linha `- ci: ... verde via` não serve: o diff do descendente `7b5e6c58` está em `docs/devops/`, fora das pastas que o G3.7 aceita. O CI do head atual `fa7a648f` está todo verde: `gh pr checks 1556` com as 10 partes da suíte, `mutação (specs do diff)` das duas specs, `mutação (lista das specs)`, `instalação`, `bateria (python 3.14)` e `árvore já provada` verdes.

## Achados
- A1 (recomendado) tests/test_jarvis_base_abertura.py:116 · os segundos da linha da abertura só casam `\d+`: o mutante `segundos=0` (scripts/jarvis:82) sobrevive, e o C4 lê esses segundos para o critério de reversão. Prove com forge-copia falsa que dorme 2 s e confira `>= 2`.
- A2 (recomendado) tests/test_jarvis_base_abertura.py:212 · o teste de FORGE_BASE inválido usa só `sim`: o mutante `0|1|2) ;;` (scripts/jarvis:35) sobrevive. Some `2` à entrada recusada (a borda logo fora do limite).
- A3 (recomendado) scripts/jarvis:81 · no sandbox, com `~/.local/state` sem escrita, o `mkdir` ou o `>` do registro falham antes da forge-copia: o aviso sai com a última linha vazia (`rc 1, 0 s): ;`). Cosmético; a sessão abre.

## Ataques próprios (antes de ler os testes do autor)
Mundo temporário próprio (`FORGE_ABERTURA_FEITA`, `SANDBOX_RUNTIME`, `TMUX` e `FORGE_*` limpos; o `FORGE_ABERTURA_FEITA` herdado da sessão me fez ver a base sem rodar, e foi limpo), plugin falso com a `bin/forge-copia` e o `forge_disco.py` **reais**, `claude` falso. Nenhum chegou à rede.

| Ataque | Esperado | Obtido |
|---|---|---|
| B1 origin `ext::sh -c 'touch <arq>'` | recusa sem rodar git | rc 2, "fora da lista positiva; nenhum git rodou nele", arquivo não criado, sessão abre |
| B2 origin `file://` | recusa | rc 2, sessão abre |
| B3 origin `git@github.com:x/y` e projeto com nome de espaço e acento | recusa; registro com nome sanitizado | rc 2; `base-na-abertura-p_q__.log` |
| B4 `.forge/config.json` numa pasta que não é repositório git | nada roda | nenhuma chamada, sem aviso, sessão abre |
| B5 repositório sem origin | recusa | rc 2 ("origin ''") |
| B6 `FORGE_BASE=` vazio | vale o padrão 1 | roda |
| B7 estado sem escrita (como no sandbox) | só avisa | rc 1, aviso, sessão abre (A3 acima) |
| B8 `.forge` como link | não escreve em `.forge` | roda a base (nada escreve ali); sem dano |
| B9 URL `https://user:tok@github.com/x/y` (credencial na URL) | recusa | rc 2 |
| B10 `FORGE_BASE=01` | recusa antes de abrir | rc 2, nada foi feito |

## Critério → teste → resultado
Os critérios são as linhas C3/C4 da tabela de ataques do desenho (`docs/arquitetura/copia-leve-disco.md`) e o comportamento do título do corte; `R-QA` pede o vermelho antes do verde.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| C4: a base é atualizada antes da sessão, com os segundos, o registro e o rc do claude | `test_abertura_atualiza_a_base_antes_da_sessao_e_mostra_os_segundos` | ordem base < sessão, teto 120, `-I`, entrada vazia | passou; cai na base |
| A1 fetch pendurado: teto corta, aviso, sessão abre | `test_teto_corta_avisa_e_a_sessao_abre` | rc 124 | passou; cai na base |
| A2 forge-copia do repositório ou do PATH nunca roda | `test_plugin_que_e_work_tree...`, `test_sem_a_forge_copia_do_plugin...` | plugin com `.git`, plugin sem a ferramenta | passou; o segundo cai na base, o primeiro já passava (guarda que a base não tinha comportamento a quebrar) |
| A3 `--atualizar` no sandbox: rc 2 da forge-copia real, o atalho só avisa | `test_dentro_do_sandbox...` | `SANDBOX_RUNTIME=1` | passou; cai na base |
| A4 origin privado (O3): rc 1, aviso com o rc | `test_falha_do_git_da_base...` | rc diferente de 0 e 124 | passou; cai na base |
| A5 plugin sem o modo | `test_sem_o_modo_no_plugin...` | texto sem `"--atualizar"` | passou; cai na base |
| A6 fora de projeto, no Forge, em subpasta de outro repositório | três testes | `config.json`, `.claude-plugin`, raiz do git | passaram; já passavam na base (a guarda nova é negativa) |
| A7 tmux: roda uma vez; sessão aberta só reanexa | `test_com_tmux_roda_uma_vez`, `test_sessao_tmux_aberta_so_reanexa` | volta dentro do tmux, `has-session` | passaram; o primeiro cai na base |
| `FORGE_BASE=0` desliga | `test_forge_base_0_desliga` | n/a | passou; já passava na base |
| A8 `FORGE_BASE` inválido recusa | `test_forge_base_invalido...` | `sim` (falta o `2`, A2) | passou; cai na base |
| Ajuda mostra a base | `test_ajuda_mostra_a_base` | `sed -n '2,15p'` | passou; cai na base |

## Cenários e resultado real
- Execução local: `python3 -m unittest tests.test_jarvis_base_abertura` · 15 testes, OK.
- Vermelho antes do verde (o autor usa `--vermelho`; rodei de novo):
  ```
  vermelho: base=24332a381ba7 head=fa7a648f345f módulos=test_jarvis_base_abertura (restrito por --modulos)
  revertidos à base: README.md, bin/forge-testes, changelog.d/v049-copia-atalho-base.md, docs/devops/v049-copia-atalho-base.md, docs/reviews/v049-copia-atalho-base.md, scripts/jarvis
  contagem: não prova (passa na base)=6; prova (asserção)=9
  ```
  Os 9 que caem na base batem com o brief. Os 6 que passam na base são guardas negativas (nada roda): quem os prova são os mutantes das guardas de `scripts/jarvis:72-75` e da reanexação (`:91`), nas duas specs.
- `bin/forge-mutante --cobertura --base 24332a38`: toda guarda do diff (`scripts/jarvis:66,69,72,73,74,75,81,91`) tem mutante (`coberta`); nenhuma sem.
- Os 15 mutantes declarados (8 + 7): a rodada local foi **recusada pelo semáforo da máquina** (`load1/nproc 1.00` acima do teto 0,75; carga 10 a 12 em 4 núcleos durante toda a janela, `forge-pesado status` livre). Nada foi executado, e não declaro a saída. Vale o CI do head: `mutação (specs do diff)` das duas specs (`v049-copia-leve-c4.json`, 8 mutantes, e `v049-copia-leve-c4-2.json`, 7) e `mutação (lista das specs)` passaram. Conferi a lista contra o diff: toda linha de guarda mudada tem mutante.
- Mutantes meus, à mão, numa cópia descartável, contra o teste do autor (`python3 -m unittest tests.test_jarvis_base_abertura`):
  - `0|1|2)` no `case` de FORGE_BASE: **sobrevive** (A2)
  - `segundos=0`: **sobrevive** (A1)
  - `inicio=999999`: cai (4 falhas)
  - rc fixo no aviso: cai (1 falha)
  - tirar o `mkdir -p "$estado"`: cai (5 falhas)
  - rodar sempre na abertura (tirar a guarda `FORGE_ABERTURA_FEITA`): cai (1 falha)
- Janela de carga: não aplicável (sem E2E de velocidade); a carga alta só afetou a rodada local de mutantes, acima.
- Acessibilidade e contrato de API: n/a (atalho de shell, sem tela nem API).

## Parecer
Aprovado. O diff faz o que o C4 pede e os ataques do desenho viram teste: os 8 do autor, e os meus 10 com a `forge-copia` real não furaram a lista positiva (`ext::`, `file://`, `git@`, credencial na URL) nem derrubaram a abertura. Os três achados são `recomendado`: dois são lacunas de teste (o código está certo), um é aviso cosmético. Não há bug a registrar em `docs/qa/bugs/`. A aprovação depende do CI do head todo verde (está) e da conferência dos mutantes pelo CI, já que a rodada local foi recusada pela carga.
