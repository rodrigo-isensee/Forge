---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-precedencia-local
commit: 6043f70577f8dfde5994b26fc5cc1a7b351167a2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, mutante da precedência entre a branch local e a da origin (E900.191, PR 1760)

Aprovado. Afrouxamento real: não.

- ci: 6043f70577f8dfde5994b26fc5cc1a7b351167a2 verde

## Perguntas do brief

**O achado A1 de `docs/qa/v052-arquivar-em-lote.md` ficou resolvido?** Sim. O mutante da guarda "a branch local vence a da origin" em `tests/mutantes/v052-arquivar-em-lote.json` agora troca a ordem das duas leituras de `bin/forge-check`, em vez de apagar a leitura da local.

**O teste passa sem a troca e cai com ela, pelo motivo certo?** Sim. Numa cópia do head no rascunho, o trecho `de` ocorre uma vez. Sem a troca, o teste citado pela spec passa; com ela, cai em 4 subtestes, todos porque a etapa `E1.1` conta a mais. `E1.1` é a branch com a local atrás da `origin`: com a ordem invertida, vale o alcance da `origin`, que o oráculo (`rev-list` da local, senão da `origin`) não dá. As branches só locais continuam resolvidas, então a queda vem da precedência.

**Os oito mutantes da spec morreram no CI?** Sim, pela conclusão do job: `mutação (specs do diff) (tests/mutantes/v052-arquivar-em-lote.json)`, job 160143469079, no sha do `commit:`, concluído `success`, com o passo do `forge-mutante` em `success` (ele sai com erro se há sobrevivente ou mutante sem veredito, e o passo preserva o código). A spec não declara equivalente. O registro do job não foi lido: o host dele está fora da rede liberada.

**O texto do changelog está certo e claro?** Sim. Descreve a troca como ela é (antes apagava a leitura da local, agora inverte a ordem) e usa o tipo `Corrigido`.

**Afrouxamento real: não.** O diff não toca código, teste nem guarda: muda o par `de`/`para` de um mutante, para um mais específico, e soma o fragmento de changelog. A lista segue com os mesmos oito mutantes e os mesmos testes declarados.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A local vence a da `origin` | `tests.test_forge_check_git_em_lote.AlcanceEmLote.test_mesma_resposta_do_rev_list_de_cada_branch` | local atrás da `origin` | passou sem a troca, caiu com ela |

## Cenários e resultado real

- `python3 -m unittest tests.test_forge_check_git_em_lote.AlcanceEmLote.test_mesma_resposta_do_rev_list_de_cada_branch` no head: 1 teste, OK.
- O mesmo com o mutante aplicado na cópia: `FAILED (failures=4)`, `AssertionError: Items in the first set but not the second: 'E1.1'`.
- CI do sha: suíte (10 partes e 3.14), passos, verificações longas, instalação, teto de pulados, catraca e mutação concluídos em `success`.
- Não há teste novo nem condição Python mudada: vermelho antes do verde e cobertura de mutantes não se aplicam. Suíte e mutação não rodadas à mão (ordem do brief).
