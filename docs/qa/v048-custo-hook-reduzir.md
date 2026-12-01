---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-custo-hook-reduzir
commit: 4d2e0d41d28370c5c086be4afe3547e8395dfb62
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 custo do hook conformidade (CUSTO-HOOK-REDUZIR, E14.811, PR 1071)

- ci: 4d2e0d41d28370c5c086be4afe3547e8395dfb62 verde
- Lido em `gh pr checks 1071` no `commit:`: 5 partes da suíte, instalação python 3.14, verificações longas, passos, teto de pulados e catraca (conferência) em pass; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes (esperam o parecer e o rótulo do dono; arquivo protegido `hooks/conformidade.py`). Os commits depois do `commit:` só tocam `docs/reviews/` e `docs/security/`.
- Cópia própria detached no head; sem escrever na árvore do autor.

## Critério → teste → resultado
Sem UX; obrigações do brief e do PR: nenhuma recusa afrouxada, corte do corpus, mutantes por guarda.
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Recusas iguais: política malformada segue bloqueando (14 casos: entrada de `caminhos` ruim, papel, ação, pacote e flags com item não texto) | `tests.test_hooks.Hooks.test_politica_de_conformidade_malformada_bloqueia` (assert de 14 políticas; rodado: OK) | item não texto em cada lista conferida pelo `map`; lista vazia segue válida | passou |
| Liberações iguais: o diff não troca nem remove fixture de liberação; `map(isinstance, x, repeat(str))` equivale a `all(isinstance(q, str) for q in x)` (mesma função, mesmos itens, curto-circuito igual) | revisão do diff + os testes de `tests.test_hooks` no CI | n/a | passou |
| Corte do corpus: a medida nova é o teto | `tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` (CI verde no head) | teto 5943555 sem ruído | passou |
| Nenhuma guarda sem mutante | `forge-mutante --cobertura --base f5c014d9`: linhas 4202, 4211 e 4240 cobertas | cada condição mudada | passou |

## Cenários e resultado real
- Mutantes (`bin/forge-mutante tests/mutantes/v048-custo-hook-reduzir.json`): os 6 morreram (linhas 4204, 4211, 4240, 4242, 4243, 4245). Spec `tests/mutantes/v0480-ordens-guarda-2.json` (trecho atualizado do mutante da linha 4204): os 6 morreram (linhas 4199 a 4206). Sobrevivente: nenhum.
- Vermelho antes do verde, a mão (o `forge-testes --vermelho` reverte também `tests/apoio_volta_unica.py` e por isso sai "não prova (passa na base)=35", sem veredito útil para este pedido): cópia com o `hooks/conformidade.py` da base f5c014d9 e o resto do head, `tests.test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks` falha: `6099771 interpretador, acima do teto de 5943555`, subprocessos 4607, em 556 casos; coincide com a medida do corpo do PR (antes 6099771, depois 5943555, -2,56%). Os 6 mutantes provam o teste de recusa; as fixtures novas passam na base (a mudança é de custo, não de decisão), então a prova de que a decisão não mudou é o conjunto das fixtures iguais mais os mutantes.
- Arquivo protegido: nenhuma recusa afrouxada (nenhuma condição removida; o diff só troca gerador por `map`); o `tests/config.json` e `tests/catraca.py` não são tocados.
- Corpo do PR traz a medida antes e depois do corpus e o vermelho; `tests/provas/v0479-corpus-custo.md` registra o mesmo.
