---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-espera-amarela
commit: 7feffe0342e21a1fe5ad264102264bc8a7fd9a2a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (E1.94, PR 1166, ESPERA-AMARELA)

Gatilhos: workflow de CI em `PROTEGIDOS` (`.github/workflows/espera.yml` com `statuses: write`, `ci.yml`, `catraca.yml`), nome do check exigido do ruleset.

- ci: 7feffe0342e21a1fe5ad264102264bc8a7fd9a2a verde (`gh pr checks 1166` rc=0: CI run 47257898722, suíte 10/10, instalação e2e no 3.14, `bateria (python 3.14)`; Catraca run 47257898745). Os exigidos `bateria` e `catraca` estão ausentes por desenho (espera dos pareceres), e os jobs de nome próprio `bateria (suíte verde, falta parecer)` e `catraca (conferência verde, falta rótulo)` aparecem verdes, o que prova o nome renderizado no GitHub.

Diff lido inteiro (`8c39a5ea..7feffe03`, 11 arquivos).

## O check exigido não é satisfeito por status de mesmo nome
- O único escritor de status é `.github/workflows/espera.yml:73`, e o `context` é sempre `$CONTEXTO`. Os dois valores dele são literais fixos, `bateria (espera parecer)` e `catraca (espera rótulo)` (`espera.yml:56-57`), escolhidos por `case` sobre `FLUXO`, que chega por `env:`. Nenhum caminho grava o contexto exato `bateria` nem `catraca`. A mudança só troca o gatilho do `pending` (`grep -qxF "$job"`, `espera.yml:61`), e `job` é uma variável local do shell, também literal, sem dado do evento.
- Os exigidos não mudam: `ci.yml:735` e `catraca.yml:92` seguem como `name: bateria${{ ... || '' }}` e `name: catraca${{ ... || '' }}`, presos por `tests/test_ci_workflow.py` (`test_exigidos_do_ruleset_seguem_com_o_nome_de_hoje`). O sufixo continua entrando só com todos os needs em success.
- Novo, e melhor que antes: `test_nenhum_job_estatico_imita_o_exigido_nem_o_status_pendente` barra job estático com o nome exigido ou com o nome do status. `test_agregador_em_espera_nunca_tem_o_nome_do_status_pendente` impede que o job verde e o status pendente voltem a dividir o mesmo nome.
- Quem forjaria: um PR do próprio repositório que nomeie um job `bateria (suíte verde, falta parecer)` só faz o `espera.yml` gravar `pending` num contexto não exigido. O resultado é amarelo, nunca verde no exigido, e o mesmo valia antes com o nome antigo. Sem caminho de ataque.
- Janela de transição (entre a `develop` e a release): o `espera.yml` da `main` procura o nome antigo, então não grava `pending`, e o ramo de `success` exige um `pending` anterior. O exigido fica ausente e barrando. Falha fechada, sem verde indevido.
- Permissões e superfície sem mudança: `contents: read` no topo, `actions: read` e `statuses: write` só no job, sem checkout, com filtro de origem e de evento (`espera.yml:38`).

## Provas executadas aqui
- `python3 -m unittest tests.test_ci_workflow.EsperaAmarelaSemNomeIgual tests.test_espera_amarela`: 21 testes, OK.
- `forge-mutante tests/mutantes/v049-espera-amarela.json` (carga 3,60): M1 a M7 morreram (`ci.yml:675`, `catraca.yml:69`, `espera.yml:61`, `espera.yml:57`, `ci.yml:735`, `catraca.yml:92`, `ci.yml:474`).

## Riscos aceitos e ferramentas
Sem risco aceito e sem achado. A ferramenta de workflow, a de auditoria de workflow e a de segredos da skill não estão no PATH (lacuna registrada). Não rodei a suíte inteira aqui (ordem do dono): vale o CI do head.
