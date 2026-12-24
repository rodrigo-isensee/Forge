---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-rodada-erro-interno-sem-vez
commit: a30c37d8796b1c2b6815ba4b82148a79551d9e13
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (erro interno no --rodada do pesado sai sem a vez, PR 1706, revalidação E1.3739)

Gatilhos: controle do Forge (`hooks/pesado.py`, trava de recurso da R-TETO).

Delta lido: 1ce318e82..a30c37d87 (`hooks/pesado.py`, `tests/test_hooks_pesado.py` e as duas specs de mutação do pedido; o resto são pareceres). A rodada anterior fica no git.

- ci: a30c37d8796b1c2b6815ba4b82148a79551d9e13 verde (run 51534647681: suíte 10/10, instalação e mutação das três specs do diff; só `bateria (espera parecer)` pendente)
- rodado aqui: `ErroInternoNaRodada` (8 testes, OK) e sondas próprias em pasta temporária, no head.

## Achado anterior
- A1: fechado. O registro do erro passa por `registrar_sob_vigia` (`hooks/pesado.py:594`), com o prazo de 0,5 s. Com um registro que não termina, o hook sai 4 em 0,7 s; antes ficava preso além de 20 s. O teste `test_registro_que_nao_termina_nao_segura_a_rodada` prova o caso, e a mutação que tira o vigia está verde no CI.

## Respostas do brief
- **O vigia novo deixa um erro virar vez pega?** Não, no que li e sondei.
  - O prazo vencido é capturado dentro de `registrar_sob_vigia` (`hooks/_comum.py:3010`), junto com qualquer outra falha do registro, e a execução segue para a saída 4.
  - O alarme que cai na borda, enquanto o vigia se desarma, também fica contido: 40.000 voltas com o registro durando perto do prazo, nenhum escape e nenhum alarme armado no fim.
  - O `--rodada` não arma outro vigia (o `executar` é chamado sem `regra_do_prazo`), então o vigia do registro não desarma nenhum prazo em curso.
  - `signal.setitimer` é lido sem alternativa, mas isso não abre caminho: onde ele falta também falta o módulo de trava que o hook importa no topo, e o hook sai diferente de 0 antes de pedir a vez.
- **Há afrouxamento real?** Não. `hooks/_comum.py` não muda, o hook comum segue pela ADR 0003, e na spec já existente só o trecho acompanha a linha trocada; guarda e teste são os mesmos.

## Sondas do delta
Todas com a trava do projeto ilegível, no head:
- registro que não termina, 25 execuções: 25 saídas 4;
- o mesmo com dois clientes reais ao mesmo tempo: os dois leem "sem_vez" em 0,7 s, e nenhuma rodada começa;
- o mesmo com a saída de erro cheia: saída 120, que o cliente lê como "sem_vez";
- o mesmo com a pasta da máquina aberta ao grupo: saída 4;
- registro que falha na hora: saída 4;
- `git` com 5 s por chamada: saída 4 em 5,6 s;
- trava consertada depois do erro: o pedido seguinte pega a vez (saída 0).

## Riscos aceitos e ferramentas
Nenhum risco aceito e nenhum achado novo. Ferramentas: leitura do delta, testes novos e sondas locais. A ferramenta local de varredura de segredos não foi usada (lacuna da rodada anterior); na leitura do delta não vi segredo. O delta não traz dependência nem workflow.
