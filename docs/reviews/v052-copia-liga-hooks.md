---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-liga-hooks
commit: f648d678aa771649edbef2d14fd972bc2ebd2883
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, E900.707 (PR 1944, volta 1)

## Achados
- A3 (recomendado) tests/test_forge_copia.py:218 · Falta o espaço depois do `=` em `antes =self.config_global...`; só formato, sem efeito no teste.

## Parecer
Aprovado. A volta 1 resolve o bloqueante da rodada anterior, dada sobre fc25ba840f4b4763d5d520184b03622f03bdfb96: a cópia nova nasce com os hooks do repositório ligados e o trabalho dela volta a ser salvo ao parar o agente.

Delta lido: fc25ba840f4b4763d5d520184b03622f03bdfb96 a f648d678aa771649edbef2d14fd972bc2ebd2883, um commit. O PR inteiro foi relido de passagem.

**A1 da rodada anterior (salvamento), resolvido.** O `FIXAS` do hooks/salvar.py ganhou o par `core.hookspath` = `.githooks`. Na cópia criada pelo `forge-copia clone` deste commit, o `config_permitida` anterior responde não e o atual responde sim.

**A2 da rodada anterior (teste cego), resolvido.** A origem do teste agora traz a `.githooks`, e ele confere que a chave foi gravada antes de conferir que ela é aceita.

## Só o par exato é aceito
Sonda com a config da cópia nova, trocando só a linha do `core.hooksPath`:

| Config local da cópia | `salvar` |
|---|---|
| `.githooks` | aceita |
| `./.githooks`, `.githooks/`, `.GITHOOKS`, caminho absoluto, com quebra de linha no fim | recusa |
| vazio ou sem valor | recusa |
| `.githooks` junto de outro valor, nas duas ordens | recusa |
| `.githooks` junto de `core.fsmonitor` ou `core.sshCommand` | recusa |

O valor aceito não executa nada nesse hook: todo git dele anula o `core.hooksPath` na linha de comando, que vence a config local. O teste novo roda o hook como processo, confere o conteúdo no commit e que nenhum hook da cópia rodou; no fim, um commit comum dispara o mesmo hook, o que prova que a isca funciona.

## Os testes juntados não perderam conferência
- **Aviso `a cópia está sem os hooks` no caso ligado:** a asserção saiu, mas a cobertura fica. Sem o `return` desse ramo, a função para com erro por `motivo` sem valor, e o teste exige saída 0.
- **Limpeza:** o teste não confere mais que a chave foi gravada. A sonda mostra que ela está na config logo antes do `limpar`, e a gravação segue presa em `LigaHooks`.
- **Leitura do valor:** passou do git para o arquivo de config da cópia; o que se compara é o mesmo.
- **Origem sem a pasta, nome que é arquivo, config do usuário, gravação que falha e revisão:** seguem com as mesmas asserções.

## O que mais foi conferido
- **Mensagem nova:** com a config do usuário já em `.githooks`, a saída diz que os hooks rodam. O teste prova com um envio real, usando outra escrita da mesma pasta.
- **ADR 0003:** o item 4 registra os quatro pares exatos, iguais aos do código.
- **Descrição do PR:** cita o efeito no salvamento, que faltava, e os 8 mutantes declarados existem na spec.
- **Tamanho:** 28 linhas em `bin/` e uma trocada em `hooks/`, dentro do teto.
- **Testes locais:** `tests.test_salvar_clone_forge_copia` e `tests.test_forge_copia`, 186 testes, OK. A suíte e a mutação são as do CI.

afrouxamento real: não. A lista do `salvar` cresce em um par exato, que não executa nada ali porque o git do hook anula o `core.hooksPath`; outro valor da chave e as demais chaves seguem recusados. Nenhuma recusa de regra muda, e a cópia de autor passa a rodar os hooks do repositório.

- ci: f648d678aa771649edbef2d14fd972bc2ebd2883 verde
