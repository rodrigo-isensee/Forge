---
tipo: revisao-devops
contrato: 1
pedido: v052
branch: melhoria/v052-ci-sem-teste-repetido
commit: 492ff411752b3061b42b15e591baacd6240a0b1e
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-30
---
# Review de devops: v052, envio só de parecer sem repetir a suíte (PR 2015, E900.1167)

## Achados

- A1 (recomendado) .github/workflows/ci.yml:322 · com o run esperado ainda aberto e uma parte já vermelha ou cancelada, os 11 verdes são impossíveis, mas o job segue esperando até o run fechar ou o prazo de 20 min; sair ao ver a falha poupa a máquina e adianta a suíte.

## Detalhes

**Aprovado.** O reaproveitamento segue falhando fechado e a espera é limitada. Nada passa a custar dinheiro.

- ci: 492ff411752b3061b42b15e591baacd6240a0b1e verde

Lido em `gh pr checks 2015`: tudo concluído e verde (as 10 partes, o teto de pulados e as três specs de mutação do diff), fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes; os jobs só de push na develop saem pulados.

afrouxamento real: sim. (1) Um run ainda aberto, com as 10 partes e o teto verdes, passa a valer; antes só run concluído. (2) A prova pode vir de um head até 10 commits atrás, não só do anterior, e um vermelho posterior em um head só de parecer do mesmo código não a invalida (os testes que leem docs seguem rodando no job do teto). Em sentido contrário, aperta: a develop comparada passa a ser a de fato testada.

### Espera, fila e envios seguidos
- **Limite do job:** o prazo de 1200 s começa depois da consulta à develop e é um só para todos os heads; a última volta pode passar dele em 60 s. Cabe nos 25 min. Chamada `gh` pendurada até o limite derruba o job `arvore`, as partes ficam puladas e o agregador reprova: falha fechada, com novo envio ou rerun.
- **Envios seguidos:** cada envio só de parecer ainda sem prova ocupa uma máquina própria na espera. O seguinte não espera o anterior, porque o artefato da base só é gravado depois da espera; ele pula esse run e usa o do código. N envios seguidos são até N máquinas paradas, e não uma; quatro pareceres no mesmo envio são uma.
- **Fila:** cada máquina parada conta no limite de jobs simultâneos da conta (número do plano não conferido aqui). Muitas esperas ao mesmo tempo podem atrasar as partes que elas esperam; o prazo desfaz o nó, e a suíte roda.
- **Pior caso de tempo:** run do código que fecha vermelho perto do prazo, ou que não fecha a tempo, soma até cerca de 20 min antes de a suíte do parecer começar.
- **Cancelamento:** envio com código cancela os runs anteriores, inclusive o que espera (`obsoletas.yml`). Envio de parecer os mantém; parecer de devops com nome diferente do último segmento da branch cancela o run do código, e então a suíte roda (comportamento anterior, fora do diff).
- **API:** até 10 consultas de run, mais 2 por minuto de espera; folga ampla para o token do job.
- **Run do código ainda sem o artefato** (job `arvore` na fila ou em curso): não há espera, a suíte roda.

### A1
`.github/workflows/ci.yml:319-323`: o laço só olha a contagem de verdes, o estado do run e o prazo. Reproduzido com o `gh` e o `sleep` falsos do próprio teste: parte 1 com `failure`, run `in_progress` que fecha na quinta volta, resultado `provada=false` depois de 5 voltas. O resultado é correto; o custo é só tempo. Sugestão: sair do laço quando algum dos 11 jobs já terminou sem `success`. Não devolve.

### Base comparada
`HEAD^1` do checkout de PR é a ponta da develop do merge de teste. Conferido neste PR: o run 52784974715 gravou `base-3d13a07b...-1`, que é um merge da develop posterior à base do brief. Os artefatos antigos, gravados com a base do evento, não abrem falha na transição: a develop só avança, então base antiga igual à ponta atual implica ter testado essa ponta.

### Segurança do pipeline (evidência para o parecer de segurança)
Permissões, segredos, ações fixadas e nome do check exigido não mudam. Os valores novos em comandos vêm de `git rev-list` e do id de run validado por expressão regular; não há interpolação nova de texto do autor.

### Ferramentas
`python3 -m unittest tests/test_ci_workflow.py`: 83 testes, OK. Duas sondas locais (A1 e o envio vazio). `actionlint` e `zizmor` faltam nesta máquina; no CI rodam no job `bateria (passos)`, verde neste head. A suíte e a mutação são as do CI. A espera nunca rodou no GitHub de verdade: só com `gh` e `sleep` falsos. A medida dos 20 PRs do corpo do PR não foi refeita; as somas dela fecham.

## Custo e rollback

**Custo (`R-CUSTO`).** Repositório público (conferido na API), runner padrão do GitHub `ubuntu-26.04`: a espera não é cobrada. Sem runner, serviço, cache ou artefato novo. Se o repositório virar privado, a espera passa a contar minutos, ainda abaixo de repetir as 10 partes.

**Se o reaproveitamento errar** (envio passou sem a suíte com código ou develop diferente da testada):
1. **Na hora, num PR:** enviar um commit vazio (`git commit --allow-empty`) e o push comum. Reproduzido: `provada=false` sem consultar a API, e a suíte roda. Fechar e reabrir o PR também desliga o reaproveitamento (evento `reopened`). "Re-run all jobs" não serve: repete o mesmo evento e pode reaproveitar de novo.
2. **De vez:** `git revert -m 1 <merge do PR 2015>` numa branch `melhoria/*`, com PR para a develop. Toca o `ci.yml`: pede os pareceres e o rótulo do dono. O revert volta junto os testes e as specs de mutação; volta também a comparação com a base do evento, que pode estar velha.
3. **Achar o erro:** o resumo do job `arvore` cita o head e o run usados.

O critério de reversão do corpo do PR é suficiente.

**Medida dos 20 PRs.** Deve ir para `docs/devops/ci-tempos.md` depois da junção, em entrega própria, junto dos tempos observados no GitHub (envios só de parecer com e sem espera). A seção "Mudança" desse arquivo ainda descreve "run anterior (concluído)" e 5 partes, e deve ser atualizada na mesma ocasião. Nada disso é condição deste PR.
