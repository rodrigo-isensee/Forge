---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-z10-registra-recusa
commit: 692888e43b7cd3af2660569f36a0fad80b856158
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1480, recusa da branch ocupada no recusas.log, E1.2122)

1ª rodada, head 692888e4. Li o diff inteiro contra a develop (86caa009): `hooks/agentes.py` (uma chamada nova em `recusar_branch_ocupada` e `branch` no conjunto fechado de motivos), os dois testes novos em `tests/test_hooks_agentes_autor.py`, a spec de mutantes e o fragmento do changelog. Reli também o caminho que a chamada atravessa: `registrar_recusa`, `anexar_ao_log`, `bloquear` e o vigia de prazo do `_comum`. CI do head pelo `gh pr checks 1480`: suíte 1 a 10, instalação, bateria e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: 692888e43b7cd3af2660569f36a0fad80b856158 verde

Teste do delta: `python3 -m unittest tests.test_hooks_agentes_autor`, 19 testes OK. Mutantes da spec `tests/mutantes/v049-z10-registra-recusa.json` pelo `bin/forge-mutante`: os três morreram (a chamada em `hooks/agentes.py:1320`, o motivo em `:1466` e o `ativos=` em `:1320`).

## Gatilhos
Gatilhos: hook de controle do R-TETO (trava de uma delegação de escrita por branch), escrita em arquivo da pasta do estado

## Achados

## Sondas

## Detalhe dos achados
**Sem vazamento do nome da branch nem do disparo.** A linha nova (`hooks/agentes.py:1320`) passa só o motivo literal `branch` e o número `len(agentes)`; `registrar_recusa` (`:1516`) descarta motivo fora de `MOTIVOS_DA_RECUSA` (`:1466`, conjunto fechado), e a linha montada em `:1521` tem só hora, `hook.nome`, `R-TETO`, os três números por `numero_da_recusa` (`:1469`, que dá `-` a tudo que não é número finito) e o motivo. Nenhum campo do brief, do prompt, da branch ou do registro chega lá. O teste novo confere a forma exata da linha e a ausência de `melhoria`. O número de reservas vigentes já ia nos outros motivos; não é dado novo.

**O rc e a mensagem da recusa não mudam.** A chamada vem antes de `bloquear` e não toca as variáveis da mensagem (`branch`, `tipo`, `hora`, a cauda): os argumentos de `bloquear` são os mesmos de antes, e `bloquear` (`hooks/_comum.py:2638`) imprime e sai 2. O teste novo confere rc 2 e o texto da recusa.

**Falha de gravar não libera.** Toda exceção comum de `anexar_ao_log` morre no `except Exception` de `:1522`, sem saída, e o fluxo segue para `bloquear`. O que não é `Exception` também não libera: o `PrazoVencido` do vigia é `BaseException` (`hooks/_comum.py:2952`), atravessa o `except` e vai ao `prazo_vencido`, que recusa o PreToolUse com R-TETO na sessão vigiada (onde este hook já está ao chegar aqui). A pasta do estado (`hook.run()`) já foi resolvida e guardada na leitura do `agentes.json`, então a gravação não acrescenta chamada de `git`. A abertura (`:1484`) usa `O_NOFOLLOW` e `O_NONBLOCK` e só escreve em arquivo regular, então nem link nem fila prendem o hook nem desviam a escrita.

Sondas executadas (não provam bloqueante; ficam aqui, não no bloco), com `recusar_branch_ocupada` sobre pasta temporária e branch `melhoria/segredo-x`: `recusas.log` como link para arquivo fora → rc 2, alvo intacto (vazio); `recusas.log` como fila nomeada → rc 2 sem travar; caso normal → rc 2 e linha `... agentes R-TETO mem_gb=- nproc=- ativos=1 motivo=branch`, sem o nome da branch. A retomada por `SendMessage` (`reservar_retomada`, `:955`) passa pela mesma função e ganha a mesma linha, com o mesmo comportamento.

**Observado, sem achado (proporcionalidade).** O teste de falha calada compara a mensagem com a pasta de estado em pasta-arquivo com a de pasta inexistente: os dois lados falham ao gravar, então ele não distingue um texto extra impresso na falha. O código não imprime nada no `except` (`:1522`), então não há risco; é qualidade do teste, do lado do code review.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do caminho de chamada, os testes do delta, os mutantes da spec e sondas locais em pasta temporária. Faltam no PATH gitleaks e semgrep (lacuna); o delta não traz segredo, dependência nem workflow.
