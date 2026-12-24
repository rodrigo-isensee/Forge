---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-doutor-apaga-abertura-antes
commit: db32d9a0252f062da345144c63d5121006a02dbc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (PR 1708, registro de abertura anulado antes da trava)

Etapa E1.3759, revalidação. Delta lido: de 04a754058 a db32d9a02 (`hooks/doutor.py`, `tests/test_doutor.py`, quatro specs de mutantes e o fragmento do changelog).

## Sondas

## Parecer
Aprovado. Os dois recomendados da rodada anterior fecharam, e o delta não trouxe achado novo deste portão.

**A1: fechado.** `test_falha_so_no_registro_de_abertura_nao_derruba_o_diagnostico` faz falhar só o `gravar_abertura`, pelo hook de verdade, e exige rc 0, o erro no erros.log e o cache `doutor` com a data do dia. O mutante que estreita o tipo dessa captura está declarado em `tests/mutantes/v049-doutor-apaga-abertura-antes-2.json`.

**A2: fechado.** A guarda da spec vizinha e o comentário do teste dizem "anula". O nome `test_v1_2e_b_trava_que_nao_abre_apaga_o_registro_velho` ficou, com um comentário acima que explica o motivo. É aceitável: a catraca só aceita teste renomeado com os mesmos valores esperados (`mesmas_assercoes`, `tests/catraca.py`), e este PR trocou o valor esperado desse teste. Renomear agora contaria como teste apagado e pediria o rótulo do dono.

**Ordem nova dos passos da abertura: correta.**
- A anulação vem antes de `caminhos_na_sessao`, que não tem captura própria no `principal`: um erro ali encerrava o hook com o registro velho no disco.
- A segunda anulação, no começo do `gravar_abertura`, não é sobra: o Stop de outra sessão pode regravar o registro entre as duas. As specs que tratam da trava trocam os dois pontos juntos, porque um cobre o outro.
- O `preparar_controle` só cria o que falta, então encontrar `abertura` já com `null` não muda nada para ele.

**`except` novo.** É um só, em `anular_abertura` (`hooks/doutor.py:400`), quando o `run()` falha.
- O corpo tem teste e mutante. O tipo não tem mutante: o teste só produz `FileNotFoundError`. A segurança já registrou isso como A3 (recomendado) no parecer dela; concordo e não repito o achado aqui.
- O recuo usa `.forge/run` da cópia principal. O `run()` só escolhe outra pasta no clone do Forge, que não é projeto e não passa do começo do `principal`.

**Corpo do PR: descreve o comportamento novo.** A seção "Volta 1" traz a anulação como primeiro passo, a independência dos arquivos acessórios e o motivo do nome mantido. O tamanho declarado confere: +27 −18 em `hooks/doutor.py`.

**Afrouxamento real: não.** O registro velho deixa de valer em mais casos, e os leitores não mudaram. As specs antigas adaptadas seguem com as mesmas guardas e os mesmos testes.

**O que rodei.** `python3 -m unittest tests.test_doutor.RegistroDeAbertura tests.test_doutor.AberturaPeloHook tests.test_forge_check_sessao_em_curso`: 58 testes, OK. `bin/forge-mutante --cobertura` e `--conferir` com a base em 04a754058: nenhuma condição sem mutante, e os trechos das specs no lugar.

**O que não rodei.** Nenhuma mutação local. Das quatro specs li só o check verde no CI, não o log de cada mutante.

- ci: db32d9a0252f062da345144c63d5121006a02dbc verde
run 51542033269: suíte, instalação e mutação das quatro specs verdes; `bateria (pareceres)` e `bateria` vermelhas só pela falta dos pareceres deste commit.
