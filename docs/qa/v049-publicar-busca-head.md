---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-busca-head
commit: 62283f8876ccc5097a8d3a1e250709151fef8288
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-28
---
# QA: v049, publicar busca o head que falta (E1.4329, PR 1910)

- ci: 62283f8876ccc5097a8d3a1e250709151fef8288 verde
<!-- `gh pr checks 1910` no head, antes dos commits de parecer: tudo concluído e verde, fora os dois de espera (parecer e rótulo). -->

afrouxamento real: não. A decisão segue presa ao sha devolvido pelo `gh` e à mesma conferência dos commits do intervalo; o que passa a ser aceito é o head que faltava na cópia e chega pela busca. A busca troca a leitura isolada pelo `git()` do forge-check, que vale a config de rede do usuário e do ambiente (e admite http): muda de onde os objetos vêm, não o que se aceita, porque o commit é identificado pelo sha.

Rótulo: sem afrouxamento real (catraca).

## Achados
- A1 (recomendado) bin/forge-check:4390 · cópia clonada só da develop: `git fetch origin`, o comando sugerido, sai 0 e não traz o head (refspec sem a branch). Só pesa se a busca automática seguir falhando; a cópia de revisão tem o refspec completo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| head presente | cenário 1 | sem busca, com o remoto inacessível | passou |
| head ausente que vem | cenários 2, 2b e GitHub | código no intervalo segue recusado | passou |
| head ausente que não vem | cenários 3, 10 e 11 | causa e comando | passou; A1 no 10 |
| cópia rasa | cenários 4 a 7 | história ausente contra história reescrita | passou |
| prazo vencido | cenário 9 | 5 s | passou |
| história reescrita em cópia completa | cenário 8 | texto "não é ancestral" | passou |
| config da cópia não roda programa | cenário 11 | programa apontado pela cópia | passou |
| testes anteriores do publicar | `tests/test_publicar_ancestral.py` | regressão | 11 testes, OK |

## Cenários e resultado real
Repositórios descartáveis com remoto real do git, sem substituir o `fetch`; chamada direta de `aceito_no_publicar`, extraída da base `6430cd181` e do head `62283f887`. Nenhum parecer de ensaio foi publicado. X é o commit revisado; H, o head do PR.

| # | Situação | Base | Head |
|---|---|---|---|
| 1 | H na cópia, remoto inacessível | aceito | aceito |
| 2 | H ausente, a busca o traz | aceito; grava ref e `FETCH_HEAD` | aceito; refs iguais, sem `FETCH_HEAD` |
| 2b | H ausente, com código | recusa o commit | recusa o commit |
| 3 | remoto inacessível | "não é ancestral" | "não está nesta cópia", `git fetch origin`; depois dele, aceito |
| 4 | cópia rasa, busca incremental | aceito | aceito |
| 5 | rasa sem a história entre X e H | "não é ancestral" | "a cópia é rasa", `git fetch --unshallow origin`; depois dele, aceito |
| 6 | rasa clonada só da develop | "não é ancestral" | idem 5; o comando sugerido resolve |
| 7 | rasa com história reescrita | "não é ancestral" | "a cópia é rasa"; depois do comando, "não é ancestral" |
| 8 | completa com história reescrita | "não é ancestral" | "não é ancestral" |
| 9 | transporte sem resposta | "não é ancestral" (o transporte do ambiente não é usado) | recusa em 5,1 s, `git fetch origin`; depois dele, aceito |
| 10 | clonada só da develop, remoto inacessível | "não é ancestral" | recusa certa; o comando sugerido não traz H (A1) |
| 11 | config da cópia aponta programas e `ext::` | nada roda | nada roda |

GitHub de verdade (só leitura, cópia descartável com X e sem H): na base, H não veio e a recusa disse "não é ancestral", a falha do cartão. No head, H veio em 0,9 s e em 1,2 s e foi recusado por ser commit de código, como devia.

Observação, sem achado: o prazo da busca caiu de 30 s para 5 s, como o PR declara. Numa primeira montagem do ensaio, sem ref local (o que obriga a baixar o repositório inteiro), a busca real estourou os 5 s e a recusa pediu `git fetch origin`.

## Testes e mutantes
- `python3 -m unittest tests.test_publicar_ancestral`: `Ran 11 tests in 23.003s`, `OK`.
- `tests/test_publicar_busca_head.py`, a suíte e a mutação: não rodados à mão (restrição do brief, máquina carregada); valem os jobs verdes do CI, inclusive as três specs de `tests/mutantes/`.
- Vermelho antes do verde: não rodei o `forge-testes --vermelho`; a diferença entre base e head está nos cenários 3, 5, 6, 7, 9, 10 e no GitHub de verdade.
- Lista de mutantes contra o diff: cada linha de guarda mudada tem mutante declarado nas specs. `bin/forge-mutante --cobertura --base 6430cd18101d921b9ab09cd61565849a8c3fcd59` não apontou condição descoberta.
- Asserções mudadas em `tests/test_publicar_ancestral.py` e `tests/test_autoria_clone.py`: seguem exigindo recusa, mensagem e nada publicado; não ficam mais fracas.
