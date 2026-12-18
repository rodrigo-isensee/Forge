---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-instala-versao
commit: 414fe0849d2d92527264cc0ec16c82a3ca9705d7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 abertura instala a versão (PR 1587, PR-2 do cartão FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO)

- ci: 414fe0849d2d92527264cc0ec16c82a3ca9705d7 verde
`gh pr checks 1587` no head: tudo verde (suíte 10/10, mutação das duas specs do diff, teto de pulados, instalação, catraca); só `bateria (espera parecer)` pendente, que espera este parecer.

afrouxamento real: não. Nenhuma guarda perdeu rigor: o `rev-parse` falho ou fora de 40 hex reprova, o sha divergente vira `falhou:sha`, e o `add` recusado por `extraKnownMarketplaces` adia sem mexer nos settings. Nenhuma frase de bloqueio, ocupação ou verificação de origem mudou.

## Achados

## Critério → teste → resultado
Tamanho: 16 linhas de produção em `bin/forge_sempre_atual.py` (diff contra a base 549cf8cf). Todas têm mutante: linhas 568 e 570 (M6, M8, M9), 583 (M7, M10, M11), 658 e 659 (M5, M12 a M16). `forge-mutante --cobertura --base 549cf8cf` não lista condição sem mutante.

| Ataque E1.2746 (PR-2) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| V2.1 instalar de dentro do Claude | `AberturaInstalaATag.test_dentro_do_claude_nao_instala` (M1) | `CLAUDECODE=1`: rc 2 e nenhuma chamada ao claude | passou, mutante morto |
| V2.2 ocupação afrouxada | `test_ocupado_nao_instala_nada` (M2) | claude vivo com agente vigente: nem `add` nem `update` | passou, mutante morto |
| V2.3 origem trocada | `test_cache_atras_poststart_deixa_a_maior_tag_no_cache` (M3) | `FORGE_REPO_URL` e `FORGE_PERMITE_LOCAL` no poststart: só a URL do plugin.json | passou, mutante morto |
| V2.4a tag fora da main | `OrigemDaTag.test_tag_fora_da_main_nada_muda` (M4) | tag sem commit na main: nada instalado | passou, mutante morto |
| V2.4c tag movida, sha | `test_sha_instalado_igual_ao_conferido_atualiza`, `test_sha_instalado_diferente_do_conferido_falha`, `test_sha_conferido_vazio_nao_barra_o_que_foi_instalado`, `test_sha_instalado_diferente_mostra_os_dois_encurtados`, `test_sha_instalado_vazio_diz_sem_sha_na_falha`, `test_conferencia_real_guarda_o_sha_da_tag`, `test_rev_parse_da_tag_que_falha_reprova`, `test_rev_parse_da_tag_com_saida_que_nao_e_sha_reprova` (M5, M6, M8, M9, M12 a M16) | sha igual, diferente, vazio, conferido ausente, rev-parse com rc != 0, saída fora de 40 hex | passou, mutantes mortos |
| V2.4b rc e V2.4d fixação | sem mudança no diff; já têm teste na base | n/a | fora do diff, sem regressão (suíte verde no CI) |
| V2.5 prova pelo nome da pasta | sem mudança no diff; o sha agora vem do `plugin list` (V2.4c) | n/a | fora do diff, reforçado pelo sha |
| V2.6 rede e custo, V2.8 `-I` | sem mudança no diff | n/a | fora do diff |
| V2.7 fonte divergente | `test_fonte_declarada_divergente_adia_sem_mexer_nos_settings`, `test_add_que_funciona_com_extra_known_na_saida_atualiza`, `test_add_recusado_por_outro_motivo_falha_add` (M7, M10, M11) | settings byte a byte iguais, sem `marketplace remove`, só rc != 0 com a palavra adia | passou, mutantes mortos |

## Cenários e resultado real
- Vermelho antes do verde, rodado por mim: `bin/forge-testes --vermelho 549cf8cfe16f6215497be3a4ca395493dbf32d42 --modulos tests.test_sempre_atual` rc 0. Saída: `vermelho: base=549cf8cfe16f head=414fe0849d2d módulos=test_sempre_atual`; 6 testes provam por asserção (fonte divergente, sha diferente, os dois sha encurtados, sha vazio, rev-parse que falha, rev-parse que não é sha), 1 prova por API ausente, 155 "não prova (passa na base)" já existiam. Os de caracterização (V2.1, V2.2, V2.3, sha igual) passam na base porque o PR só fixa esse comportamento; cada um tem mutante que o derruba.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-abertura-instala-versao.json`: M1 a M16 morreram, nenhum sobrevivente. `tests/mutantes/v047-sempre-atual-21.json` (S86 reescrito ao trecho novo): todos morreram.
- Oráculo `tests/test_oraculo_sempre_atual.py`: a edição (o claude falso grava e lista `gitCommitSha`, 7 linhas) foi assumida por mim, QA (E1.2767, commit 414fe084). Nenhuma asserção do oráculo mudou, só o falso que simula a CLI real.
- Janela de carga: não se aplica (sem E2E de navegador); a suíte roda no check-run do mesmo sha.
