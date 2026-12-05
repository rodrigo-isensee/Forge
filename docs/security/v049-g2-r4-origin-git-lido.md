---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r4-origin-git-lido
commit: d604e1614213f1b0d3fe7029fdba6237267eb329
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1216, E1.428, G2 R4)

Escopo: diff `086cb87f..d604e161`, um commit: `bin/forge_pareceres.py:128` (o `origin` de `repositorio_do_remoto` lido pelo `git_lido`), o teste `RemotoDoPr.test_c23_origin_por_git_config_no_ambiente_ignorado` (`tests/test_forge_pareceres.py:321`), a spec `tests/mutantes/v049-g2-r4-origin-git-lido.json` e o fragmento do changelog. Os commits seguintes (`08da4a25`, `9e365391`) só trazem os pareceres de review e QA.

## Gatilhos
Gatilhos: arquivo em PROTEGIDOS (`bin/forge_pareceres.py`, `tests/catraca.py:50`), leitura de status de parecer (G2, M1.4, M18.1). Afrouxa: não (nenhuma guarda, teste ou regra sai; a troca só tira o ambiente herdado de uma leitura).

## Conferência
- Pergunta fixa do G2, depois da troca. Gravar um status que conta: só a conta dona do repositório do `origin` (`contas_aceitas`, `bin/forge_pareceres.py:52-55`); o `publicar` recusa se `gh api user` não é ela (`:366`) e grava no repositório do `origin` (`:161`). Fazer contar: `agregado` (`:169-172`) e `ler` (`:219-224`) filtram pelo `creator` nessa conta antes do mais novo (M1.2). O único insumo local das duas pontas é o `origin`, e o caminho pelo ambiente `GIT_*` (`GIT_CONFIG_COUNT/KEY/VALUE` com `remote.origin.url` ou `url.<x>.insteadOf`, `GIT_CONFIG_GLOBAL`, `GIT_DIR`) que trocava a conta aceita e o repositório lido fica fechado. O portão do merge (CI e catraca no Actions) não lê o ambiente local e não muda.
- O `git_lido` não abre caminho novo: ele tira as `GIT_*` e soma `SEM_CONFIG_DA_COPIA` (`:24`, `:317-325`: hooks, fsmonitor e `ext::` desligados); `remote get-url` não executa nada nem vai à rede. Os ramos de erro dão a mesma URL vazia e a mesma `Recusa` (`:129-131`). O que o processo antigo herdava fora das `GIT_*` (`HOME`, `XDG_CONFIG_HOME`) segue herdado, igual ao antes: não é caminho novo (ver o cartão abaixo).
- `forge-fechar`: o diff não o toca; o `promover-homolog` segue lido pelo blob conferido (`bin/forge-fechar:492-493`), e o `forge-fechar` não importa este módulo.
- Sondas locais num repositório temporário com `origin` `https://github.com/dono/repo.git`: `git remote get-url origin` cru com `GIT_CONFIG_*` de `url.https://github.com/outro/projeto.git.insteadOf` devolve `outro/projeto`; `repositorio_do_remoto` no head devolve `('github.com', 'dono', 'repo')`. Com `HOME` ou `XDG_CONFIG_HOME` apontando para uma config com o mesmo `insteadOf`, devolve `('github.com', 'outro', 'projeto')` (resíduo de antes do diff, fora dele).
- Testes: `tests.test_forge_pareceres` no head, 179 OK; o teste novo, OK.

- ci: d604e1614213f1b0d3fe7029fdba6237267eb329 verde
Checks do commit pela API: todos `success`, fora os de push na develop (`skipped`); a `catraca (espera rótulo)` espera o rótulo do dono.

## Detalhe dos achados
Cartão (fora do delta, G1.2; não bloqueia este PR): o `git_lido` (`bin/forge_pareceres.py:320`) tira as `GIT_*` mas herda `HOME` e `XDG_CONFIG_HOME`, de onde o git lê a config global; um processo com essas variáveis trocadas reescreve o `origin` por `insteadOf` e muda a conta aceita nas leituras locais (`ler`, `forge-vigia`). Caminho: o próprio agente que roda a leitura, no ambiente dele; ganho: um aprovado falso só na leitura local, pois a escrita vai ao repositório trocado e o portão do merge não usa o ambiente local. Severidade: baixa. Correção mínima: no `env` do `git_lido`, depois do filtro, `GIT_CONFIG_GLOBAL=/dev/null` e `GIT_CONFIG_NOSYSTEM=1`, com um teste por `HOME` e outro por `XDG_CONFIG_HOME`. Esforço: P. Dono: o autor do `bin/forge_pareceres.py`.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, as sondas locais acima, o arquivo de teste afetado e a API de checks; sem varredura de segredo, pois o diff não traz configuração nem credencial.
