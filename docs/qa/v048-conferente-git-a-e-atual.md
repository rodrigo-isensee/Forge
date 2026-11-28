---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-conferente-git-a-e-atual
commit: 16c1f2b21d81f76dfdde78b866a5290caf193a39
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 CONFERENTE-GIT-A-E-ATUAL (E14.118)

CI do head: `bateria` e as partes 1/5 e 4/5 da suíte falharam no run do sha 16c1f2b21d81f76dfdde78b866a5290caf193a39; partes 2, 3, 5, instalação, catraca e pareceres passaram. Não há linha `ci: ... verde` porque o CI do head não está verde.

## Achados
- A1 (bloqueante) agents/conferente.md:21 · o texto novo leva o agente a 6970 caracteres, acima do teto 6936: test_orcamento_instrucao.test_nenhum_agente_passa_do_teto cai no CI (parte 1/5) e local; encurtar o texto, subir o teto afrouxa
- A2 (bloqueante) tests/test_conferente_estavel.py:78 · a seção "Comandos permitidos" mudou e o hash fixado (COMANDOS_SHA) não foi atualizado: test_secao_identica cai no CI (parte 4/5) e local; o autor não rodou este módulo

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Pedido: `git branch -a` aceito | test_passam_as_formas_de_leitura (`-a`, `-a --list`, `-a --contains`) | só leitura | passou; vermelho na base (prova por asserção) |
| Pedido: `--show-current` só sozinho | test_passam_as_formas_de_leitura; M1 e M2 | argumento junto recusado | passou |
| Pedido: escrita segue recusada (21 formas) | test_a_e_show_current_nao_abrem_escrita (21 contadas) | `-a` agrupado, `-D/-d/-m/-M/-c/-f`, `--all`, abreviação, `=valor` | passou (passa também na base: é recusa preservada, esperado) |
| Q9 realinhado | versao-033-qa.json Q9 | `-r` | morreu |
| Teto de instrução do agente | test_orcamento_instrucao | teto 6936 | FALHOU (A1) |
| Seção de comandos estável | test_conferente_estavel.test_secao_identica | hash da seção | FALHOU (A2) |

## Cenários e resultado real
- Módulo: `python3 -m unittest tests.test_guarda_conferente`: 28 testes, OK.
- Vermelho: `bin/forge-testes --vermelho origin/develop --modulos test_guarda_conferente`: `vermelho: base=0885e4f8ba32 head=16c1f2b21d81`; `test_passam_as_formas_de_leitura · H=ok · B=falha · prova (asserção)`; contagem: não prova (passa na base)=27; prova (asserção)=1.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-conferente-git-a-e-atual.json`: M1 a M4 morreram; `versao-033-qa.json`: Q1 a Q12 morreram. `--cobertura --base 0885e4f8…`: linhas 1424 e 1429 cobertas.
- Sondas extras em `forma_de_leitura_git`: `-a --`, `-a ''`, `--show-current ''`, `-A`, `--all`, `-a --contains -D`, `-a --contains=-D` recusadas; `-a -a` e `-a --list x` aceitas (leitura). Nada além das duas leituras passou.
- Diff: o código do hook e os testes do pedido estão corretos; os dois bloqueios são testes existentes que a mudança de texto de `agents/conferente.md` quebra e que o autor não rodou.
