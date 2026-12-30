---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-ensaio-e-sinal
commit: 7e47f17f150b4cd13039dbf2d360466eacf8ce41
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052

PR 1993, etapa E900.1008. O ensaio da limpeza está correto. A parada atinge, num caso reproduzido, um processo que a ferramenta não abriu.

- ci: 7e47f17f150b4cd13039dbf2d360466eacf8ce41 verde
- afrouxamento real: não. Nenhuma cópia que ficava passa a sair; a busca do PR grava menos do que antes; o A1 é defeito da parada nova, não controle enfraquecido.

## Achados
- A1 (bloqueante) bin/forge-copia:2709 · a parada encerra todo descendente, inclusive o que já era filho do processo antes de a ferramenta tomar o lugar dele (exec do shell, escrito ou implícito no último comando). Reproduzido: na base o processo alheio segue vivo; no head, morre
- A2 (recomendado) bin/forge-copia:2720 · o sinal vai pelo número lido antes, sem conferir que ainda é o mesmo processo: o neto que acaba entre a leitura e o envio libera o número. Visto, não reproduzido; janela curta. Conferir a hora de início junto do A1

## Sondas
- S1 · bash -c 'sleep 300 & exec forge-copia limpar <cópia>' com o git preso, e SIGTERM na ferramenta · espera: o sleep, aberto pelo shell, segue vivo · obtido: o sleep morre (na base, segue vivo)
- S2 · bash -c 'sleep 300 & forge-copia limpar <cópia>' com o git preso, e SIGTERM na ferramenta · espera: o sleep, aberto pelo shell, segue vivo · obtido: o sleep morre (na base, segue vivo)

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief. O A1 bloqueia como defeito de comportamento provado.

## Detalhe dos achados
**A1.** Severidade baixa (perda de trabalho em curso do próprio usuário; sem ganho para terceiro). O `abertos` (`bin/forge-copia:2689`) toma por "aberto pela ferramenta" tudo o que descende do número dela. O exec mantém o número e os filhos do shell, então o que o shell pôs em segundo plano antes entra na conta e recebe SIGTERM e, em 3 s, SIGKILL. Contraria o texto da própria regra ("só eles", `bin/forge-copia:170` e `:2714`) e o critério de reversão do PR. Os testes novos cobrem o vizinho em outra árvore, não o filho herdado. Correção mínima, em `ligar_parada` (`bin/forge-copia:2729`): guardar, antes de abrir qualquer processo, os filhos que já existem, por número e hora de início; o `abertos` não os conta nem desce por eles; havendo algum, não ligar a adoção de netos órfãos, para o neto de um herdado não virar filho da ferramenta. Teste: S1 e S2. Esforço P. Dono: o autor do PR.

**A2.** Severidade informativa. O filho direto não tem o número reaproveitado (ninguém o recolhe durante o tratador), e a tabela é relida a cada volta; resta o neto, entre a leitura e o envio. Correção mínima: guardar a hora de início na leitura e conferi-la com o processo já preso por descritor, antes de enviar por ele. Esforço P. Dono: o autor do PR.

**Conferido sem achado:**
- Tradução dos números entre espaços de processo: usa a coluna do espaço da ferramenta (`bin/forge-copia:2697`); sem `/proc` que sirva, nenhum sinal.
- Pasta do ensaio (`bin/forge-copia:1781`): modo 700 mesmo com umask 0, nome aleatório, criada de forma exclusiva e apagada no fim; `TMPDIR` que é link funciona igual. `TMPDIR` apontado para dentro da cópia põe a pasta ali enquanto o ensaio roda: na árvore, a cópia fica; no `.git`, a pasta some no fim. É escolha de quem chama e não solta cópia.
- O desvio de objetos só existe no ensaio; a rodada que apaga confere de novo, sem ele (`bin/forge-copia:1836`).
- Busca do PR sem ref pelo refspec da config e sem limpeza automática (`bin/forge-copia:1547`): só aperta a conta de commits.
- `com_teto` devolve o tratador de antes e o sinal ignorado por quem chamou segue ignorado.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Feito: leitura do diff, `tests/test_copia_ensaio_e_sinal.py` (22 testes, verde) e sondas em pastas e processos descartáveis, na base e no head. A suíte e a mutação são as do CI. Nenhuma varredura de segredo ou de dependência foi rodada à mão.
