---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c1
commit: 8e777c5598c86c34823a0a1a648f6b45a33b1cf3
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2708, PR 1584, 1º corte da mescla automática na develop)

Revisado o diff `be2df20d..8e777c55` (um commit): `bin/forge-fechar` (+43), `tests/test_fechar.py` (+2, o `gh` falso do 3c), `tests/test_fechar_automatico.py` (14 testes), as duas specs em `tests/mutantes/v049-mescla-automatica-c1*.json` e o fragmento do `changelog.d/`. Contra a lista da E1.2575 (`docs/security/ataques-mescla-automatica-develop.md`, branch `melhoria/v049-mescla-automatica-develop`): RB4 e RB8 e a parte de falha fechada do RB3.

## Achados
- A1 (bloqueante) bin/forge-fechar:2628 · Ramo de falha da leitura do diff do 3c sem teste: `|| die "não li os arquivos"` trocado por `|| true` e `if cod` por `if False` sobrevivem (S1, S2); no 1.º o diff ilegível vira elegível (falha aberta). A spec dá o `if cod` por coberto, mas só mata a troca do `--no-renames`.
- A2 (recomendado) bin/forge-fechar:2604 · O corpo do PR diz que `bin/forge-fechar` é arquivo protegido e marca o rótulo pedido, mas a PROTEGIDOS da catraca não o lista (este comentário o diz) e a catraca saiu verde sem rótulo. Alinhe o corpo ao afrouxamento real (não) ou deixe o rótulo como pedido da etapa, sem dizer que a catraca o exige.
- A3 (recomendado) bin/forge-fechar:2617 · O 1.º item do RB4 (a catraca pediu ou pede o rótulo) não está no código nem na lista do 2.º corte do PR. Hoje a cobertura é indireta (catraca vermelha sem rótulo; rótulo aplicado para no 3c); o rótulo pedido e depois tirado é o CA6 do RB3. Ponha-o na lista do 2.º corte.

## Sondas
- S1 · spec própria: `|| die "parou no passo 3c: não li os arquivos` trocado por `|| true ...`, `bin/forge-mutante --processos 1` com tests.test_fechar_automatico · espera: morreu · obtido: sobreviveu (bin/forge-fechar:2628)
- S2 · spec própria: `if cod:` trocado por `if False:` no Python do 3c, `bin/forge-mutante --processos 1` com tests.test_fechar_automatico · espera: morreu · obtido: sobreviveu (bin/forge-fechar:2624)

## Parecer
Reprovado por A1. O resto do corte está correto e no tamanho (43 linhas, um comportamento):

- **RB8:** `melhoria/*` recusada antes de tudo (`:333`); a base só `origin/develop` pelo `case` de sempre (`:327-331`) e o PR reusado só com `baseRefName` igual ao alvo (passo 3); rascunho, fork, login `[bot]`/`app/`/vazio e `is_bot` param no 3c; combinação com `--promover`, `--lote`, `--laco`, `--corte`, `--limpar` e `--esperar-rotulo` recusada. Login nulo ou vazio desloca os campos do `read` e cai no `bot != false`: falha fechada, conferido na leitura.
- **RB4:** título com `afrouxa-regra` (mais largo que o `[afrouxa-regra` da catraca, sem caixa: só estreita), rótulo aplicado por linha exata, e diff `--no-renames` contra a PROTEGIDOS lida da catraca conferida pelo blob (sem cópia) mais os extras do RB4. CA11, CA12 e CA15 cobertos por teste.
- **RB1:** o 3c só acrescenta paradas antes da cadeia; sem a opção nada muda (teste e mutante da linha `:2670`). `--armar` segue recusado.
- **A1:** a leitura do PR e a dos rótulos têm teste do ramo de falha; a do diff não, e é a que decide o portão. Sugestão: teste que faz o `git diff` do 3c falhar (por exemplo, o `remoto_sha` ausente no clone, ou a catraca com blob divergente para o `carregar`) e espera `não li os arquivos` sem merge; e um mutante por linha (o `|| die` e o `if cod`), sem reaproveitar o do `--no-renames`.
- **A3:** a frase da E1.2694 manda listar no PR o que fica para o 2.º corte; o item falta. Não bloqueia porque o disparo ainda não existe (nada chama `--disparo`).

**Rótulo do dono e catraca (pergunta do brief):** a catraca não deve cobrar o rótulo neste PR. `bin/forge-fechar` não está na PROTEGIDOS, e o RB4 o põe fora do caminho **automático** (feito aqui pela MANUAIS_AUTOMATICO), não na catraca. Pô-lo na PROTEGIDOS faria todo conserto do `forge-fechar` depender do dono: decisão de produto fora deste corte. O rótulo pedido na E1.2694 é pedido da etapa e fica a critério do dono; o merge deste PR já é manual. Quem afrouxa de fato é o 2.º corte (o disparo, em workflow, que a catraca já cobra pelo `.github/workflows/`). Marca de rótulo no corpo: ver A2.

**afrouxamento real: não.** A opção só põe paradas antes da mesma cadeia, presa ao head; nada a invoca ainda; FECHAR-SEM-AUTO-MERGE e a recusa do `--armar` ficam como estão.

Ferramentas citadas, sem refazer: `bin/forge-mutante --cobertura --base be2df20d…` deu todas as guardas cobertas (só duas linhas de texto sem mutante, que não são guarda); shellcheck e mutação das duas specs verdes no CI. A mensagem do commit diz `--automatico` e a opção é `--disparo`: só nota, não se corrige sem reescrever o histórico (R-VERIFY).

- ci: 8e777c5598c86c34823a0a1a648f6b45a33b1cf3 verde
Run 50215152138 (ci) e 50215152263 (catraca): concluídos e verdes no head; pendente só `bateria (espera parecer)`, que espera os pareceres.
