---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-renomeia-laco
commit: b83e141e995010dd862c50dde2b17d702667fb04
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049, semáforo PR-3 (laço do hook vira `esperar_na_fila`), E1.3325, PR 1655

Aprovado. Renomeação pura, sem mudança de comportamento.

- ci: b83e141e995010dd862c50dde2b17d702667fb04 verde

`gh pr checks 1655` com o head em b83e141e: todos concluídos e verdes (suíte 10 partes, instalação, mutação das specs do diff, catraca, teto de pulados); pendente só `bateria (espera parecer)`; skipping são os jobs de push e a cobertura informativa.

## Achados
- A1 (recomendado) tests/test_esperar_a_vez_unica.py:92 · nenhum teste acusa o alias `esperar_a_vez = esperar_na_fila` em hooks/pesado.py (sonda: 55 testes OK com ele). Anterior ao PR; já é a ideia SEMAFORO-ALIAS-SEM-TESTE, sem cartão novo.

## Julgamento da lacuna declarada (A1)
Não bloqueia. No head não há alias nem segunda definição (busca e AST). O teste da medida só procura `def` em três arquivos de `bin/`, e já era assim antes do PR. Um alias futuro não mudaria o comportamento, só devolveria a ambiguidade do nome. Correção registrada na ideia: varrer também `hooks/`, incluindo atribuição.

## Critério → teste → resultado
O PR não tem especificação de UX nem `CA-n`; os critérios são o "O que muda" e o "Como medir" do PR.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só o nome muda em `hooks/pesado.py` e nos 2 testes | CT-01: AST do head igual à da base renomeada | n/a | passou nos 3 arquivos |
| `principal` chama o laço pelo nome novo | CT-02: mutante RL-M1 (`hooks/pesado.py:497`) | nome antigo no chamador | morreu |
| O corpo do laço segue coberto | CT-03: mutante RL-M2 (`hooks/pesado.py:530`) | sessão encerrada | morreu |
| Uma só `def esperar_a_vez` em `bin/` e `hooks/` | CT-04: busca | n/a | 1 (`bin/forge_semaforo.py:27`) |
| Comportamento da fila inalterado | CT-05: 5 módulos | prazo, recusa, órfão | 55 testes, OK, 1 pulado |
| Nenhuma spec antiga quebrada pelo nome | CT-06: 138 trechos de specs sobre o hook, base x head | n/a | só o trecho da spec nova muda (não existe na base) |

## Cenários e resultado real
- Módulos de CT-05: `test_hooks_pesado`, `test_pesado_v046`, `test_pesado_fila`, `test_esperar_a_vez_unica`, `test_forge_semaforo`. O pulado é `test_zumbi_de_verdade_nao_e_vivo` (`/proc` de outro namespace no sandbox); o CI o roda.
- Vermelho antes do verde: não se aplica (renomeação, sem teste novo nem regra nova).
- Cobertura de mutantes: `bin/forge-mutante --cobertura --base fcc789a27bb39eba0d7926065e592dc03118faa0` não listou condição sem mutante.
- Rodada de mutantes (o semáforo da máquina saiu 3 no sandbox e a rodada seguiu com folga declarada):

```
forge-mutante: pedido=v049-semaforo-renomeia-laco rev=b83e141e9950 spec=c677f1e3cafccebb3550cc22f6603d754017f34bdb31f7b2a86e6143a604e51d
RL-M1 · morreu · hooks/pesado.py:497
RL-M2 · morreu · hooks/pesado.py:530
```
