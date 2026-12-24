---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-rodada-erro-interno-sem-vez
commit: 1ce318e82b7e7988944d1237d30e9b2aa1ef34db
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (erro interno no --rodada do pesado sai sem a vez, PR 1706, E1.3723)

Gatilhos: controle do Forge (`hooks/pesado.py`, trava de recurso da R-TETO).

- ci: 1ce318e82b7e7988944d1237d30e9b2aa1ef34db verde (run 51524567864: suíte 10/10, instalação e mutação das duas specs do diff; só `bateria (espera parecer)` pendente)
- rodado aqui: `ErroInternoNaRodada` (6 testes, OK) e sondas próprias em pasta temporária, no head e na base 5b9de9bec.

## Respostas do brief
- **Algum erro interno ainda sai como vez pega?** Nenhum que levante exceção, nos casos lidos e sondados. Trava ilegível, trava com bytes inválidos, estado da máquina que não grava e erro no meio da espera na fila saíam 0 na base e saem 4 no head. A falha antes do `executar` sai diferente de 0, e o cliente só lê 0 como vez (`bin/forge_semaforo.py:43`). O estado malformado que o hook já tratava sem exceção segue como na base, fora deste delta.
- **A nova saída deixa uma trava presa?** Não. O erro sai dos dois `with` antes da captura, o que solta os flocks, e o `finally` de `esperar_na_fila` tira a senha: a fila ficou com 0 senhas e o pedido seguinte pegou a vez. Se a gravação falha entre o estado do projeto e o da máquina, a trava do projeto fica com o processo cliente e vale só enquanto ele vive, até `TRAVA_S`; é igual na base.
- **Deixa uma rodada travada?** Para sempre, não; por até 300 s, sim, se o registro do erro não termina (A1). O cliente corta no teto dele e lê "sem_vez".
- **Há afrouxamento real?** Não. O `--rodada` só fica mais restrito, o hook comum segue pelo `principal` e pela ADR 0003, e `hooks/_comum.py` não muda. Na spec `v048-remover-trava-pesado.json` mudam só os ids e o trecho que acompanha a linha; guardas e testes são os mesmos.

## Achados
- A1 (recomendado) hooks/pesado.py:593 · O registro do erro roda sem o vigia de 0,5 s que o `executar` lhe dava: se não termina, a rodada espera o teto do cliente (300 s) e sai sem o aviso. Reproduzido: base 0,9 s, head preso além de 20 s. Usar `registrar_sob_vigia`.

## Sondas

## Detalhe dos achados
A1. Evidência: `hooks/pesado.py:593` chama `hook.registrar_erro(erro)` direto; na base, o mesmo erro chegava ao `executar`, que registra por `registrar_sob_vigia` (`hooks/_comum.py:3128`). Sonda com a trava ilegível e um registro que não termina: na base, saída 0 em 0,9 s; no head, preso quando a sonda o cortou em 20 s. Com o cliente real e o teto dele em 4 s: "sem_vez" em 4,2 s no head, "pega" em 1,3 s na base.

Impacto: demora, sem vez indevida. A falha cai para o lado seguro, os flocks já estão soltos e nenhuma outra rodada fica retida. Não há ganho para terceiro: a pasta de estado é do próprio usuário. Por isso é recomendação, de severidade baixa, e não bloqueia.

Correção mínima: trocar a chamada por `registrar_sob_vigia(hook, erro, signal.setitimer)`, importado de `_comum`, e somar um teste em `ErroInternoNaRodada` com o registro que não termina, que espere a saída 4 em poucos segundos. Esforço P. Dono: autor da E1.3553.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e dos dois clientes, testes novos e sondas locais. A ferramenta local de varredura de segredos não está no PATH (lacuna); na leitura do diff não vi segredo. O diff não traz dependência nem workflow.
