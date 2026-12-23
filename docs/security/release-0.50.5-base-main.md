---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5-base-main
commit: d227937d8ce7f087a0b7b69120702bf0dfa37f36
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: release-0.50.5, base do CI no teste dos rotulados (E2.26, PR 1676)

**Há afrouxamento real: não.** O diff muda uma linha, `tests/test_catraca.py:5149`: a chamada passa `GITHUB_BASE_REF` vazio. Nenhuma asserção nem valor esperado muda, e `tests/catraca.py` fica igual.

Gatilhos: nenhum item da lista da `R-SEGURANCA` no diff; o parecer foi pedido porque o arquivo prova a catraca, um controle do Forge.

- ci: d227937d8ce7f087a0b7b69120702bf0dfa37f36 verde

## Achados

## Sondas

## O que foi conferido
- **Causa.** Sem o conserto e com a base `main` no ambiente, o teste falha com rc 1 e `lista da main: incompleta (não li o git, o PR atual ou o repositório)`. É a falha fechada de `tests/catraca.py:2045` funcionando: o teste simula a API fora do ar e herdava a base do CI. O defeito era do teste, não da catraca.
- **O token segue sem vazar, com prova.** Numa cópia, troquei o tipo da exceção pelo texto dela em `tests/catraca.py:2697`. O teste consertado reprova e mostra o token fictício na saída. As asserções das linhas 5150 a 5153 seguem ativas.
- **A lista da main segue com falha fechada, provada em outra classe.** Em `ListaDaMain`, `test_api_sem_o_pr_atual_decide_pela_base_do_actions` cobre o mesmo caso (API sem resposta e base `main`) e exige rc 1. Ele reprova se a catraca ignorar a base do CI (`tests/catraca.py:2045`). `test_leitura_que_falha_barra` reprova se a exceção deixar de virar falta (`tests/catraca.py:2051`).
- **Não depende mais da base.** `RotuladosDaLeva` e `ListaDaMain` passam (27 testes) com a base `main`, `homolog`, `develop`, vazia e ausente.

## Limites
- O CI deste PR roda com a base `develop`. Com a base `main`, rodei só as duas classes acima; a suíte inteira nessa base só se conhece no PR para a main.
- O auxiliar `roda` de `RotuladosDaLeva` ainda herda a base do ambiente nas outras chamadas. Hoje nenhuma delas muda de resultado com isso, e não há caminho de ataque.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff e da catraca, as duas classes de teste, três alterações temporárias numa cópia descartável e o CI (run 51348176559 e catraca no run 51348176473). Sem varredura de dependências ou de segredos por mim: o diff não traz dependência nem credencial, e o token do teste é fictício.
