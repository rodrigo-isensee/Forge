---
tipo: revisao-devops
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-sem-teste-repetido
commit: c98e9b152537bbccc8c7aedd16a682aebb264570
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-30
---
# Review de devops: v052, modelo de CI sem suíte repetida na junção (PR 2021)

- ci: c98e9b152537bbccc8c7aedd16a682aebb264570 verde

afrouxamento real: não. O portão de merge não muda: em PR a suíte roda como antes e o `ci` segue exigindo `success`, ou o pulo com "só documento". No push, o pulo só sai com prova de que a mesma árvore ficou verde no PR; na dúvida a suíte roda, e o agregador reprova pulo sem prova. O que deixa de existir é a segunda execução de conteúdo idêntico, que não barrava merge. A asserção alterada em `tests/test_modelo_ci.py` acompanha a condição nova.

## Achados
- A1 (recomendado) templates/projeto/.github/workflows/ci.yml:94 · passo só de push no job da suíte (publicar, implantar), ou job que dependa dela, deixa de rodar na junção com `ci` verde; o modelo não avisa no próprio job, e a nota do changelog só trata do primeiro caso. Sugestão: comentário no job.
- A2 (recomendado) templates/projeto/.github/workflows/ci.yml:107 · o cache da stack entra neste job; cache salvo em run de PR não vale para a base nem para outros PRs, e o push que o regravava nela agora é pulado: PR pode instalar sem cache e gastar mais minutos. Sugestão: medir e, se preciso, gravar o cache no push.
- A3 (recomendado) templates/projeto/.github/workflows/ci.yml:1 · `actionlint` e `zizmor` ausentes na estação: o workflow não passou por eles nesta revisão; quem instala é `scripts/preparar-estacao.sh`.

## Detalhes
Aprovado. Nenhum defeito provado no que o PR muda.

### Quem publica ou implanta no job da suíte
O modelo não publica nada no push: o único envio (preview) é restrito a PR e não muda. Num projeto que tenha acrescentado passo de push ao job da suíte, o passo não roda quando ela é pulada, e o `ci` sai verde com o motivo no resumo. Um job separado com `needs` da suíte também é pulado. Pela regra do GitHub Actions, o pulo se propaga pela cadeia de dependências: um job com `needs: [ci]` precisa de função de status na condição (por exemplo `!cancelled()` junto do resultado `success` do `ci`). Esse comportamento vem da documentação do Actions; não foi executado aqui. A falha é para o lado de não implantar, mas é silenciosa (A1).

### Falha da consulta
Cada uma das três chamadas tem `timeout 30`, o erro não derruba o passo e a saída fica `ja_testada=false`: a suíte roda. Os testes novos cobrem resposta ausente em cada chamada e passaram no CI. No pior caso são 90 s dentro dos 3 min do job `mudança`; se o job estourar o prazo, o `ci` fica vermelho, não verde. O erro da consulta é descartado, então o log não diz por que a suíte rodou.

### O que foi conferido
- Consulta do PR mesclado, com o mesmo filtro e `env.SHA`, contra a API real (leitura, commit base desta branch): devolveu o PR e o head esperados.
- Consulta das rodadas por `head_sha` contra a API real: o maior id saiu como inteiro, aceito pelo padrão numérico do passo.
- `tests/test_modelo_ci.py`: 35 testes, OK. A suíte, a mutação e `tests/test_modelo_sem_teste_repetido.py` são as do CI do head.
- `gh pr checks 2021` no head: concluídos sem falha, `catraca` verde, pendente só a espera dos pareceres; os jobs de push constam como pulados.
- Não provado: o passo inteiro dentro de um run de push de um projeto, com o token do job. As permissões acrescentadas são só de leitura e, se faltarem, a suíte roda.
- Ferramentas ausentes: `actionlint`, `zizmor` (A3).

## Custo e rollback
`R-CUSTO`: sem custo novo. Nenhum job, artefato, cache, runner ou serviço pago acrescentado; as consultas usam o token do próprio run. Ganho: a duração do job da suíte em cada junção provada. Custo: até três consultas no job `mudança`; quando a prova falha, o gasto é o de antes, mais essas consultas. O efeito sobre o cache está em A2.

Volta: reverter o commit no modelo; em projeto que já copiou a mudança, reverter o commit do `ci.yml` dele (ou tirar `needs.mudanca.outputs.ja_testada != 'true'` da condição da suíte). Reexecutar o run do push não força a suíte, porque a prova é lida de novo; para rodar o mesmo conteúdo sem reverter, abra um PR, que sempre roda a suíte.
