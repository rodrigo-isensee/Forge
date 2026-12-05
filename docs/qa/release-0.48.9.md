---
tipo: qa
contrato: 1
pedido: release-0.48.9
branch: melhoria/v049-marca-0489
commit: 0c7c4366aa97a564b7722fb131fcacb2c3fdef0b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: release-0.48.9

Marca da 0.48.9 (PR 1197) e a leva inteira `origin/main..head` (170 arquivos, 84 de teste: 29 novos, 55 mudados). Sem teste, mutação nem suíte rodados aqui (ordem do dono sobre memória); a evidência de execução é o CI do PR.

- ci: 0c7c4366aa97a564b7722fb131fcacb2c3fdef0b verde

## Achados
- A1 (recomendado) .github/workflows/diario.yml:128 · sem placar de mutação da leva no head: o diário (o PR não o roda) falhou em 04/12 05:55 num sha antigo, com v0433-integracao-11 e v0441-o1-acao vivos; ambas fora do diff.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E2.2: CI do head todo verde | `gh pr checks 1197` (suíte 10 partes, py 3.14, catraca, pulados, instalação) | n/a | passou; só `bateria (espera parecer)` pendente, o exigido que aguarda estes pareceres |
| E2.2: testes mudados sem enfraquecer | diff de asserções e `skip` em `tests/` contra a main | afrouxar limite, apagar asserção | passou, com as notas abaixo |
| E2.2: placar de mutação da leva | CI do PR | n/a | não verificável (A1) |

## Cenários e resultado real
Testes mudados, lidos no diff (asserções removidas × acrescentadas):
- `test_forge_check_pr`: o 404 conjunto de regras e proteção virou casos separados (regras 404, sem rede e fora da forma reprovam; só o 404 da proteção clássica avisa). Mais estrito, não menos.
- `test_forge_pareceres`: troca de tupla com campos novos; +45 asserções (C5, C21, P1, sondas).
- `test_esperar_estado`: o caso "sem checks é pendente" foi reescrito para "sem rodada sai com sem-ci", com os casos de pendente de verdade e o teto de voltas.
- `test_pesado_livre`: limiar 6,0/5,9 virou 3,1/2,9 (E1.272, folga de 3 GB no total); o piso do projeto ganhou teste próprio (3,9/4,1). O número afrouxa por decisão registrada, e a fronteira segue testada dos dois lados.
- `test_hooks_volta_propriedades`: teto fixo de 3,0 s virou `prazo_da_decisao()` (3,0 s por padrão, alongado pela carga, nunca acima do prazo do merge); o teste passa a medir o prazo de produção.
- `test_sempre_atual`: pids fixos trocados por variáveis; +5 asserções.
- Nenhum `skip`/`expectedFailure` novo: a única ocorrência é um id de teste citado em lista de esperados.
- Specs de mutantes: 25 mudadas; os pares `de`/`para` acompanham a reescrita do código (mesma troca, linha deslocada); nenhum `equivalente` novo.
