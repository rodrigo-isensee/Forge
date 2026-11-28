---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-forge-check-da-arvore
commit: 64aa84357a55ec4324ef973e5d452fdaf115b1ee
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 · FECHAR-USA-FORGE-CHECK-DA-ARVORE (E14.112, volta 1)

Revalidação do delta 6037cc12..64aa8435 (Base-sha 0885e4f8). Delta lido (`forge-check parecer delta`): `revalida: sim (desatualizado: bin/forge-fechar mudou depois do parecer)`; li só bin/forge-fechar, changelog.d/, tests/test_fechar.py, tests/test_fechar_check_da_arvore.py e tests/mutantes/v048-fechar-forge-check-da-arvore{,-2}.json.

- ci: 64aa84357a55ec4324ef973e5d452fdaf115b1ee vermelho (run 46196273137, `suíte (python 3.12, parte 1/5)` em failure)

## Achados
- A1 (bloqueante) tests/test_fechar_check_da_arvore.py:86 · CI do head vermelho: test_testes_tocados (test_mapa_lista_todo_modulo_que_usa_o_forge_check) acusa `faltam no mapa FORGE_CHECK: ['test_fechar_check_da_arvore']` (`bin/forge-check` nas linhas 86 e 94); reproduzido local. Pôr no FORGE_CHECK de bin/forge-testes:160 ou no discard do teste.

## Parecer
**Reprovado**, só pelo CI vermelho do head (A1, defeito provado: a suíte falha). O código do delta está correto no meu portão e, com o A1 corrigido sem tocar em bin/forge-fechar, o portão fica aprovado na volta.

Código (bin/forge-fechar): a A2 da segurança segue o link do próprio script até o arquivo real (:246-251; laço com link cíclico não alcança este ponto, o bash recusa abrir o script antes); a A1 e a A3 conferem o ao lado depois da linha `forge-check usado:` (:478) e antes do passo 1: link recusado com o alvo na mensagem (:482), origin/develop sem `bin/forge-check` recusada (:484) e blob do ao lado (`git hash-object --no-filters`) igual ao da `refs/remotes/origin/develop`, buscada antes pelo FECHAR-NUNCA-AUTO (:486). Entre a escolha (:269) e a conferência só há criação de log e o fetch já existente; `die` está definido (:106). O modo de teste não muda. Tamanho (H1): cerca de 20 linhas de código, um comportamento. Commits em Conventional Commits com a etapa; fragmento do changelog atualizado.

Testes: 13 casos (S1-S3 da segurança, develop sem forge-check, link quebrado, variável sem modo de teste, PATH sem forge-check, mais os antigos), com o falso anotando quem foi chamado. O mixin `AmbienteFechar` só move `setUp`, `git`, `chamadas` e `tearDown` para a base; `Fechar` herda os mesmos métodos, então os testes antigos não mudam (meus A1 e A2 da 1.ª rodada resolvidos pelo FCA-M10 e pelo mixin). Rodei `python3 -m unittest tests.test_fechar_check_da_arvore`: 13 OK; `python3 -m unittest tests.test_fechar`: 115 OK; `shellcheck bin/forge-fechar`: rc 0.

Mutantes: `bin/forge-mutante --processos 1` com as duas specs: FCA-M1..M10 `morreu` (:269, :247, :249, :481, :482, :484, :486, :478), rc 0; uma guarda por linha mudada, todas com teste do ramo de falha.

CI: run 46196273137 do 64aa8435 concluído em `failure`; as partes 2-5 da suíte, instalação, passos e verificações longas verdes; a parte 1/5 falha no A1. `bateria (pareceres)`, `bateria` e `catraca` esperam parecer.
