---
tipo: revisao-devops
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-sem-teste-repetido
commit: 783408570d5ae7f4e7539537e4c7cdb9e3436766
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-30
---
# Review de devops: v052, modelo de CI sem suíte repetida na junção (PR 2021)

- ci: 783408570d5ae7f4e7539537e4c7cdb9e3436766 verde

afrouxamento real: não. O portão de merge não muda: em PR a suíte roda como antes e o `ci` segue exigindo `success`, ou o pulo com "só documento". No push da junção, o pulo só sai com prova de que a mesma árvore ficou verde no PR; na dúvida a suíte roda, e o agregador reprova pulo sem prova. O acerto revisto só aperta essa prova (uma rodada no head, primeira tentativa, PR que nunca trocou de base). O que deixa de existir é a segunda execução de conteúdo idêntico, que não barrava merge; a nota do changelog diz o que ela ainda pegava (falha que depende de algo fora do conteúdo).

## Achados
- A2 (recomendado) templates/projeto/.github/workflows/ci.yml:113 · o cache da stack entra neste job; cache salvo em run de PR não vale para a base nem para outros PRs, e o push que o regravava nela agora é pulado: PR pode instalar sem cache e gastar mais minutos. Sugestão: medir e, se preciso, gravar o cache no push.
- A3 (recomendado) templates/projeto/.github/workflows/ci.yml:1 · `actionlint` e `zizmor` ausentes na estação: o workflow não passou por eles nesta revisão; quem instala é `scripts/preparar-estacao.sh`.

## Detalhes
Aprovado. Nenhum defeito provado no delta `ec6c6e3f96d9836177f7bb30d8296eeb34381069..783408570d5ae7f4e7539537e4c7cdb9e3436766`.

### O que mudou no passo da junção
- Rodada: vale só quando há exatamente uma no head do PR, concluída, verde e na primeira tentativa. Reabrir o PR no mesmo head gera outra rodada e a suíte roda no push: perde-se economia, sem custo além do que já havia antes da branch.
- Base: consulta nova aos eventos do PR; qualquer troca de base (pedida ou automática), lista vazia ou com página cheia deixa de ser prova.
- Falha em qualquer consulta interrompe a cadeia de `&&` e mantém `ja_testada=false`: a suíte roda.

### Permissão
`pull-requests: read`, já concedida ao job, basta para listar os eventos de um PR: a documentação da API aceita leitura de issues ou de pull requests. As permissões do job seguem `contents`, `actions` e `pull-requests`, todas de leitura; nenhuma escrita nova. Só o comentário da linha mudou.

### Recomendados do guia
- A4 fechado: o guia e o changelog avisam que a condição também publica em push só de documento. O comentário do modelo não repete o aviso.
- A5 fechado: o guia traz a condição completa, com `github.event_name == 'push'`.

### O que foi conferido
- `tests/test_modelo_ci.py`: 35 testes, OK. A suíte, a mutação (as duas specs) e `tests/test_modelo_sem_teste_repetido.py` são as do CI do head.
- Filtro novo dos eventos contra a API real, leitura, no PR 2021: devolveu `mesma`.
- `gh pr checks 2021` no head: suíte, mutação, instalação e `catraca` verdes; falham só `bateria (pareceres)` e `bateria`, que esperam o parecer; os jobs de push constam como pulados.
- Não provado: o passo inteiro num run de push de um projeto, com o token restrito do job. Se uma consulta for recusada, a suíte roda.

## Custo e rollback
`R-CUSTO`: sem custo novo. O delta não acrescenta job, artefato, cache, runner, permissão ou serviço pago; soma uma leitura da API por push nas branches do fluxo, com o token do próprio run e teto de 30 segundos. O efeito sobre o cache está em A2.

Volta: reverter o commit no modelo; em projeto que já copiou a mudança, reverter o commit do `ci.yml` dele (ou tirar `needs.mudanca.outputs.ja_testada != 'true'` da condição da suíte). Reexecutar o run do push não força a suíte, porque a prova é lida de novo; para rodar o mesmo conteúdo sem reverter, abra um PR, que sempre roda a suíte.
