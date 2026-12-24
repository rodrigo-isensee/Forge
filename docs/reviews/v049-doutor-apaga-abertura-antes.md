---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-doutor-apaga-abertura-antes
commit: 04a75405862376cdca42c15fe19f96a5d1022d48
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (PR 1708, registro de abertura anulado antes da trava)

## Achados
- A1 (recomendado) hooks/doutor.py:450 · Visto por leitura: esta captura passou a receber a falha da trava, e nenhum teste a isola. No teste da `.trava` que é pasta, o `registrar` falha em seguida na mesma trava, e o `executar` grava o mesmo erro com rc 0. Falta caso em que só o `gravar_abertura` falha e o cache `doutor` sai.
- A2 (recomendado) tests/test_doutor.py:1906 · Texto antigo: o nome do teste diz "apaga", e o corpo espera `null`. O mesmo na guarda de tests/mutantes/v049-versao-abertura-registro.json:78 e no comentário de tests/test_doutor.py:1709 ("o apagou"). Dizer "anula", ou "apaga se o `null` não grava".

## Sondas

## Parecer
Aprovado. O diff faz o que a E1.3554 pede: com a trava presa ou trocada por uma fila, o registro da sessão anterior deixa de valer antes da espera. São +22 −19 linhas em `hooks/doutor.py`, num comportamento só.

**Gravar `null` serve aos dois leitores do registro? Sim.**
- `ler_abertura` (`hooks/doutor.py:364`) só devolve dicionário: `null` vira `None`, e o `marcar_atras_desde` do Stop sai sem gravar. `test_registro_fora_da_forma_nao_e_regravado_pelo_stop` já cobre o `null`.
- `prova_de_sessao_em_curso` (`bin/forge-check:13800`) lê por `objeto_estrito`, que levanta ValueError no que não é objeto, e a prova dá falso. `tests/test_forge_check_sessao_em_curso.py:225` cobre o `null`.
- A busca em `hooks/`, `bin/` e `scripts/` não achou terceiro leitor. O `null` é também o valor que o `preparar_controle` e o `bin/forge-init` já gravam, e o arquivo não some do disco, como o `denyWrite` do sandbox precisa.

**O teste novo prova a guarda do registro reescrito inteiro, da spec vizinha? Sim.** `test_registro_que_volta_antes_da_trava_nao_e_herdado` planta o registro velho, com uma chave a mais, depois da anulação e antes da trava. O mutante que mescla o antigo herdaria essa chave, e a igualdade cai. No CI deste commit ele consta como `morreu` (`hooks/doutor.py:387`). O teste antigo da V1.2c já não distingue esse mutante, porque o registro está anulado quando ele o lê; segue válido como teste de comportamento.

**Há afrouxamento real? Não.** O registro velho deixa de valer em mais casos, e nenhum leitor aceita `null` como prova. A anulação fora da trava só pode tirar o registro válido de outra sessão, o que leva ao bloqueio, não à tolerância. O teste da V1.2d ignora só a gravação de `null`; a gravação com dados segue exigida dentro da trava.

**Capturas de erro.**
- `anular_abertura`, `except OSError` (`hooks/doutor.py:400`): testada com `null` que não grava, e com mutante declarado no corpo.
- `contextlib.suppress(OSError)` (`:401`): testada com arquivo ausente e com permissão negada, e com mutante que estreita o tipo.
- `except OSError` sob a trava (`:390`): testada com cache ilegível e com gravação que falha, e com mutante no corpo.
- A captura do `principal` (`:450`) não é nova, mas ganhou um caso: achado A1. Não bloqueia: sem ela, o `executar` ainda registra o erro e sai com 0; perde-se só o diagnóstico daquela abertura.

**O que rodei.** `python3 -m unittest tests.test_doutor.RegistroDeAbertura tests.test_doutor.AberturaPeloHook tests.test_forge_check_sessao_em_curso`: 55 testes, OK. `bin/forge-mutante --cobertura` e `--conferir` com a base do brief: rc 0 nos dois.

**O que não rodei.** Sondas de mutação minhas, para estreitar o tipo das três capturas: o `forge-mutante` recusou três vezes por carga da máquina. O que digo dessas capturas vem de leitura e das specs do CI. Li no log do CI os resultados de `v049-doutor-apaga-abertura-antes.json` e de `v049-versao-abertura-registro.json`, todos `morreu`; da `v049-versao-abertura-registro-3.json` li só o check verde.

- ci: 04a75405862376cdca42c15fe19f96a5d1022d48 verde
run 51527184424 concluído com sucesso no `commit:`; pendente só a `bateria (espera parecer)`, que espera os pareceres.
