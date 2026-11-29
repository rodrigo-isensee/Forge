---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-git-sem-lazy-fetch
commit: 3bcf94955e214bb00de76716834b563b35502945
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 git sem lazy fetch, volta 1 (delta 726b8f53..3bcf9495, E14.330)

- ci: 3bcf94955e214bb00de76716834b563b35502945 verde

`forge-check parecer delta`: intervalo 726b8f53..3bcf9495; no domínio: scripts/preparar-estacao.sh, tests/mutantes/v048-git-sem-lazy-fetch.json, tests/test_preparar_estacao.py.

## Critério → teste → resultado
| Obrigação do delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Prova isolada da config (GIT_CONFIG_GLOBAL=/dev/null, NOSYSTEM, templateDir vazio) | test_config_global_do_usuario_nao_entra_na_prova | config/hook do usuário | passou; falha na base |
| Controle positivo: sem a variável a leitura tem de funcionar | test_sem_controle_positivo_a_falha_nao_aprova | leitura que falha nos dois casos não prova | passou; falha na base |
| Retorno 0 respeita / 1 ignora / 2 erro de montagem com o passo | test_commit_que_falha_e_erro_de_montagem_com_o_passo, test_mktemp_que_falha_e_erro_de_montagem, test_clone_parcial_que_nao_sai_nao_conta_como_respeito | cada passo de montagem | passaram; falham na base |
| Mensagem de atualizar o git só no rc 1 | test_git_que_ignora_a_variavel_e_recusado_com_o_que_atualizar, test_git_que_respeita_a_variavel_segue | rc 1 x rc 0/2 | passaram (regressão, passam na base) |
| Pelo comportamento, não pela versão; sem git pula | test_a_conferencia_e_pelo_comportamento_nao_pela_versao, test_sem_git_o_passo_e_pulado | versão x comportamento | passaram (regressão) |

## Cenários e resultado real
- Vermelho (`bin/forge-testes --vermelho 726b8f53721812d42bfbb25110d4a3ba5cd76734 --modulos test_preparar_estacao`): `vermelho: base=726b8f537218 head=3bcf94955e21`; 9 testes, 5 provam por asserção (B=falha), 4 de regressão passam na base como esperado; todos H=ok.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-git-sem-lazy-fetch.json`, spec c370b186f080, rev 3bcf94955e21): M1 a M10 todos `morreu`; nenhum sobrevivente. Cada linha de guarda mudada (isolamento, controle positivo, rc, chamada com o rc) tem mutante.
- CI do head: ver a linha `ci:` acima (suítes 1 a 5, instalação, catraca, árvore provada verdes; `bateria` e `bateria (pareceres)` esperam parecer).
