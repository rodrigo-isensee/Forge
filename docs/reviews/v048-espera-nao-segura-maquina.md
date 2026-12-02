---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-espera-nao-segura-maquina
commit: 41d4c80c10783682ba05373ab1c40914168fdab6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1117, Espera não segura máquina, 1.ª rodada, E14.1237)

Diff lido: `ae642996f..41d4c80c1` (3 commits): `.github/workflows/espera.yml`, `docs/protecao-de-branch.md`, o fragmento em `changelog.d/`, as três specs `tests/mutantes/v048-espera-amarela*.json`, a spec nova `tests/mutantes/v048-espera-nao-segura-maquina.json` e `tests/test_espera_amarela.py`. O brief fixa `Revisar-sha: 295eab59`. Depois dele entrou o 41d4c80c, que só realinha as specs, e o pedido é revisar o head atual. Por isso o `commit:` é o 41d4c80c, o mesmo SHA do CI.

## O que conferi
- **Sem polling e sem job preso.** O gatilho agora é `workflow_run` com `workflows: [CI, Catraca]` e `types: [completed]` (espera.yml:20-22). O `pull_request` saiu. Saíram também o `while`, o `sleep`, `TETO`, `INTERVALO`, `SECONDS` e a matriz de duas pernas. O job lê uma vez os jobs do run que disparou o evento, por `RUN_ID` (:58), grava no máximo um status e termina. O `timeout-minutes` caiu de 45 para 5 (:38). No PR 1117 não aparece nenhum check `espera em andamento`, o que confirma que nada nasce junto com o PR. O `test_nenhum_job_fica_em_laco_de_espera` cobre o comportamento: com o `sleep` falso no PATH, o script não dorme e não consulta a lista de runs em nenhum caminho.
- **Contexto exigido inalterado.** O diff não toca `ci.yml` nem `catraca.yml`. Os nomes `bateria` e `catraca` e a lista de checks exigidos em `docs/protecao-de-branch.md` continuam os mesmos. O workflow segue gravando só `bateria (espera parecer)` e `catraca (espera rótulo)`, só `pending` ou `success`, e nunca o contexto exato (test_4 e test_5, mutantes E12 e E20). O `test_9` prende `name: CI` e `name: Catraca`, que são os nomes que o `workflows:` do gatilho usa.
- **Endurecimento do `workflow_run`.** O `if` exige `workflow_run.event == 'pull_request'` e `head_repository.full_name == github.repository` e exclui o Dependabot (:36). O job não faz checkout e não usa `uses:`. Os dados do evento entram só por `env:`. As permissões são `actions: read` e `statuses: write`. A supressão do zizmor vale só para a linha do gatilho e traz justificativa; o test_7c fixa que é a única. O zizmor do CI (`bateria (verificações longas)`) saiu verde.
- **Concorrência.** O grupo é por `head_sha` e nome do fluxo, com `cancel-in-progress: false`. Os eventos do mesmo head e do mesmo fluxo ficam em fila, na ordem em que os runs terminam. A Catraca já cancela o run antigo (`catraca.yml:14-15`), então um run velho com espera não termina depois do novo.
- **Mesmo veredito.** Job de espera verde grava `pending` qualquer que seja a conclusão do run. `success` só vai por cima de um `pending` antigo e com o agregador exato verde. Run que não terminou verde não mexe no sinal. API que não lê é vermelho. A única diferença de tempo é que o amarelo aparece no fim do run, e não no meio. Como o agregador é o último job, isso não muda nada na prática.
- **Limite declarado.** O `workflow_run` só lê o arquivo da `main`. Da junção na `develop` até a release, o amarelo não aparece. O check exigido continua ausente e barrando, sem mudar veredito. Isso está no comentário do workflow, na proteção de branch e no changelog.
- **Mutantes realinhados sem enfraquecer.** A contagem continua: E1 a E20, mais M1 a M5 novos. Cada troca de E17 a E20 tira uma guarda que deixou de existir e põe outra do desenho novo, e cada uma tem teste que a mata:
  - E17: do tipo `labeled`/`edited` do gatilho para `workflows: [CI, Catraca]` → `[CI]`.
  - E18: do `created_at >= DESDE` para a consulta pelo id do run, contra a lista de runs do head.
  - E19: do "CI não espera no rótulo" para o filtro `event == 'pull_request'`.
  - E20: de `unlabeled|edited` para o contexto de CI, que nunca é o exato `bateria`. É o par do E12 que faltava.
  
  E16 deixou de ser "o laço dorme" e virou "nenhum laço". Os testes de comportamento que saíram (polling, rótulo e `DESDE`) testavam um código que não existe mais.

## Ferramentas citadas
- ci: 41d4c80c10783682ba05373ab1c40914168fdab6 verde. É o `gh pr checks 1117` com tudo em pass no head: runs CI 46785082536 e Catraca 46785082739 `completed success`, suíte 1/10 a 10/10, passos, pareceres, verificações longas, python 3.14, instalação, teto de pulados, árvore, catraca (conferência). Os `bateria (espera parecer)` e `catraca (espera rótulo)` são a espera do parecer e do rótulo.
- testes do diff: `python3 -m unittest tests.test_espera_amarela tests.test_textos_ci_custo` deu 17 testes OK e depois OK.
- mutantes: `bin/forge-mutante --processos 1`, uma spec por chamada, em 41d4c80c1078. `v048-espera-amarela.json` matou E1 a E9, `-2.json` matou E9 a E16, `-3.json` matou E17 a E20 e `v048-espera-nao-segura-maquina.json` matou M1 a M5. Nenhum sobreviveu.
- cobertura: `bin/forge-mutante --cobertura --base ae642996fbd3a0279575f46f3daa37c620f11728` saiu com rc 0. Ela lista as três specs como editadas e `não coberto: .github/workflows/espera.yml` como informação.
- rótulo: o título traz `[afrouxa-regra: R-CONFORMIDADE]` por causa da supressão do zizmor. O rótulo é do dono (`catraca (espera rótulo)`), e este parecer não o dispensa.

## Achados
- A1 (recomendado) tests/mutantes/v048-espera-amarela-2.json:5 · id E9 repetido entre v048-espera-amarela.json e -2.json (já na base ae642996): o forge-mutante recusa as três specs juntas e obriga uma chamada por arquivo; renumerar o segundo E9 num cartão
- A2 (recomendado) tests/test_espera_amarela.py:113 · a asserção de "dormiu" == 0 repete o que o laço de casos acima já prova; enxugar no próximo toque do arquivo

## Parecer
Aprovado. O espera.yml deixa de prender máquina: dispara pelo fim do run, lê uma vez e sai. O veredito e os contextos exigidos são os mesmos. O realinhamento dos mutantes troca cada guarda extinta por outra equivalente do desenho novo, e todos os 25 mutantes das quatro specs morrem. Os dois achados são recomendados e viram cartão depois do merge.
