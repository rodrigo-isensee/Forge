---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-atalho-base
commit: 82f495fb9379741012af9253a521e06ddad3e24d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049-copia-atalho-base (PR 1556, E1.2530, revalidação do delta b9962b06..82f495fb; a rodada anterior E1.2513 segue abaixo)

- suíte: 82f495fb9379741012af9253a521e06ddad3e24d rc=0 módulos=test_jarvis_base_abertura
- ci: 82f495fb9379741012af9253a521e06ddad3e24d verde

## Revalidação E1.2530 (delta b9962b06..82f495fb)
Delta lido (forge-check parecer delta): scripts/jarvis (a linha que testa se o registro existe: o que não existe diz "não foi escrito"; o existente e vazio diz "sem saída no registro ..., que ficou vazio"), tests/test_jarvis_base_abertura.py (teste novo e STUB_COPIA_MUDA) e tests/mutantes/v049-copia-leve-c4-3.json.

- Vermelho antes do verde: forge-testes --vermelho b9962b06 --modulos test_jarvis_base_abertura deu "contagem: não prova (passa na base)=18; prova (asserção)=1". O teste novo test_registro_escrito_e_vazio_nao_diz_que_nao_foi_escrito cai na base (H=ok, B=falha). Dos 18 que passam na base, test_registro_que_nao_se_escreve_avisa_sem_linha_vazia (meu A3) segue verde e é o que mata o mutante "sempre verdadeiro".
- Mutantes: forge-mutante tests/mutantes/v049-copia-leve-c4-3.json foi recusado pelo semáforo (load1/nproc 1.00 no teto 0,75; rc 2, nada executado; não declaro saída da ferramenta). À mão, numa cópia, com a troca exata de cada spec contra o módulo: mutante da direção "sempre falso" (false no lugar do teste -e) cai com 4 falhas, entre elas o teste da spec; mutante da direção "sempre verdadeiro" (true no lugar do teste -e) cai com 1 falha, a do teste da spec; o head sem mutação roda 19 testes, OK. A prova da ferramenta é o job de mutação da spec c4-3, verde no CI do head.
- Lista contra o diff: a única linha de guarda mudada tem dois mutantes, um por direção.
- CI do head 82f495fb: gh pr checks 1556 com as 10 partes da suíte, mutação das três specs e da lista, instalação, bateria (python 3.14), árvore já provada, catraca (conferência) e parecer-seguranca verdes; pendentes só bateria (espera parecer) e pareceres, que esperam o parecer.

Aprovado no delta: o review A1 está fechado com teste que prova, os dois mutantes morrem, sem achado novo e sem bug a registrar.

## Rodada anterior (E1.2513, delta 357ddab3..b9962b06)

Leitura do CI na hora: `gh pr checks 1556` mostrou as 10 partes da suíte, `mutação (specs do diff)` das duas specs, `mutação (lista das specs)`, `instalação`, `bateria (python 3.14)`, `árvore já provada` e `catraca (conferência)` verdes no `b9962b06`. O run `49749777458` depois foi cancelado só nos jobs `bateria (pareceres)` e `bateria` (os que esperam o parecer) pelo envio do parecer de devops (`0728682f`, só `docs/devops/`); os demais jobs do run ficaram `success`. O head do PR agora é `0728682f`, com o run dele em andamento; o `Revisar-sha` é `b9962b06`.

## Delta lido (`forge-check parecer delta`)
`bin/forge-copia` (função `sem_credencial`), `scripts/jarvis` (umask, `-x`, última linha), as duas specs de mutantes e os testes `test_jarvis_base_abertura.py` e `test_jarvis_limpa_wt.py`.

## Os A1-A3 do QA anterior
- A1 (segundos): resolvido. `test_os_segundos_da_linha_sao_os_da_forge_copia` (forge-copia falsa dorme 2 s; confere `>= 2` e `< 30`). Meu mutante `segundos=0` agora cai (1 falha).
- A2 (FORGE_BASE inválido): resolvido, e a leitura do autor está certa. O autor testa `sim`, `2`, `01`, `10`, `-1`; `0` e `1` são os valores válidos e já têm teste próprio (`0` em `test_forge_base_0_desliga`; `1` é o padrão que os outros testes da abertura exercitam, e o vazio é o B6 do parecer anterior). Recusar `0` ou `1` seria o contrário do contrato. A borda logo fora (`2`) e os vizinhos de texto (`01`, `10`) cobrem a lista positiva `0|1`. Meu mutante `0|1|2)` agora cai (1 falha).
- A3 (aviso com a última linha vazia): resolvido. `test_registro_que_nao_se_escreve_avisa_sem_linha_vazia` (estado é um arquivo, não pasta): o aviso diz `sem saída, o registro ... não foi escrito`. Meu mutante que volta a `$ultima` pura cai (1 falha).

## Teste da credencial e FORGE_BASE=0 em test_jarvis_limpa_wt
- `test_credencial_do_origin_fora_da_tela_e_do_registro`: usa a `forge-copia` e o `forge_disco.py` reais, origin `https://usuario:SEGREDO_FALSO@github.com/dono/repo.git`; confere a tela com `https://***@github.com/dono/repo`, o segredo fora da tela e do registro, e o registro só do dono (`mode & 0o077 == 0`). Cai na base (`B=falha`). Mutantes meus: M16 (voltar a `{url!r}`) cai (1 falha); trocar a regex de `sem_credencial` cai (1 falha); tirar o `umask 077` cai (1 falha).
- `FORGE_BASE=0` em `tests/test_jarvis_limpa_wt.py`: isola o módulo da limpeza da base na abertura (a base é de `test_jarvis_base_abertura`). Os dois módulos passam juntos (39 testes, OK) e o `test_forge_base_0_desliga` guarda o valor.

## Critério → teste → resultado (delta)
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| QA A1: segundos são os da forge-copia | `test_os_segundos_da_linha_sao_os_da_forge_copia` | 2 s dormidos, teto 30 | passou; cai na base |
| QA A2: FORGE_BASE fora de 0/1 recusa | `test_forge_base_invalido_recusa_antes_de_abrir` (5 subtestes) | `2`, `01`, `10`, `-1`, `sim` | passou; mutante `0|1|2` morre; não cai na base porque o código já recusava, a prova é o mutante |
| QA A3: registro não gravável avisa sem linha vazia | `test_registro_que_nao_se_escreve_avisa_sem_linha_vazia` | estado sem escrita | passou; cai na base |
| Segurança A1: credencial fora da tela e do registro, registro só do dono | `test_credencial_do_origin_fora_da_tela_e_do_registro` | `usuario:senha@`, modo do arquivo | passou; cai na base |
| Review A1: forge-copia sem execução não roda | `test_forge_copia_sem_execucao_nao_roda_e_avisa` | `chmod 644` | passou; cai na base |
| Isolamento do módulo da limpeza | `tests/test_jarvis_limpa_wt.py` com `FORGE_BASE=0` | n/a | passou (39 testes nos dois módulos) |

## Cenários e resultado real
- Execução local: `python3 -m unittest tests.test_jarvis_base_abertura tests.test_jarvis_limpa_wt` · 39 testes, OK.
- Vermelho antes do verde:
  ```
  vermelho: base=357ddab3fb98 head=b9962b0667a2 módulos=test_jarvis_base_abertura (restrito por --modulos)
  revertidos à base: bin/forge-copia, docs/devops/..., docs/qa/..., docs/reviews/..., docs/security/..., scripts/jarvis
  contagem: não prova (passa na base)=9; prova (asserção)=9
  ```
  Caem na base: os segundos (A1), o registro não gravável (A3), a credencial, a forge-copia sem execução, `sem_a_forge_copia_do_plugin_nao_usa_a_do_path` e o teto. Os 9 que passam na base são guardas negativas, `FORGE_BASE` inválido (o código já recusava) e testes já existentes; os mutantes é que os provam.
- Mutantes declarados do delta (M16 em `v049-copia-leve-c4-2.json`; M7 e M8 atualizados em `v049-copia-leve-c4.json`): `bin/forge-mutante --base 357ddab3fb989661df97d9755319a7d98b6f32af ...` foi **recusado pelo semáforo da máquina** (`load1/nproc 1.00` no teto 0,75; `pesado: semáforo indisponível no sandbox`). Nada executado, e não declaro a saída da ferramenta. Rodei à mão, numa cópia, a troca exata de cada um contra o módulo de teste, e eles caem como a spec pede:
  - M16 (`{sem_credencial(url)!r}` por `{url!r}`): cai (1 falha)
  - M7 (`[ ! -x "$ferramenta" ]` por `false`): cai (2 falhas, os dois testes da spec)
  - M8 (`) || rc=$?` por `) || true`): cai (5 falhas, entre elas o teste da spec)
  Vale também o CI do `b9962b06`: `mutação (specs do diff)` das duas specs verdes. Conferi a lista contra o diff: toda linha de guarda mudada (`-x`, `umask`/rc, `sem_credencial`) tem mutante.
- Janela de carga: n/a (sem E2E de velocidade); a carga só impediu a rodada da ferramenta de mutantes, acima.
- Acessibilidade e contrato de API: n/a (atalho de shell).

## Parecer
Aprovado no delta. Os três achados do QA anterior estão resolvidos com teste que prova (vermelho na base ou mutante que cai), o teste da credencial fecha o A1 da segurança com a ferramenta real, e o `FORGE_BASE=0` no módulo da limpeza só isola. Sem achado novo, sem bug a registrar em `docs/qa/bugs/`. A aprovação vale pelo CI do `b9962b06` (verde) e pelos mutantes conferidos à mão, porque a ferramenta foi recusada pela carga.
