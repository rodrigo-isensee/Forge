---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-taskstop
commit: 5c6180eff9ee35422f91b965733dde361203304c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049, TaskStop do Jarvis (PR 1193, E1.275)

Gatilhos: controle do Forge (ferramenta nova do agente principal, invariantes em `tests/config.json`).

Volta da rodada de `a67849be` (o parecer daquela rodada não chegou à branch; os achados A1 e A2 vieram no brief da volta E1.276). Delta lido `a67849be..5c6180ef`: `tests/config.json` (dois invariantes novos, cada um com regra e porquê) e `changelog.d/v049-jarvis-taskstop.md`; `docs/qa/v049-jarvis-taskstop.md` é parecer de outro portão. Código, hook e workflow: sem mudança.

## Resultado
- A guarda de encerrar (`TaskStop`) está no texto e presa por teste: `skills/trabalho-em-paralelo/ritmo-e-corte.md:45` (conferir pelo estado e nunca encerrar no meio de commit, envio ou junção) e `agents/jarvis.md:38` (ler o `ritmo-e-corte.md` antes de encerrar tarefa).
- O corte no passo 4 de `agents/jarvis.md:29` (sai "detalhe em `fluxo-do-pedido`") não tira regra com ID nem invariante; a skill segue apontada no passo 1. Nenhum invariante foi removido nem afrouxado: o diff de `tests/config.json` desde a base só acrescenta trechos e estende um porquê.
- `TaskStop` só encerra tarefa ou agente da própria sessão; não dá escrita, rede nem privilégio novo. O risco é de integridade (commit, envio ou junção interrompidos), coberto pela guarda acima.

## Achados anteriores e estado
- A1 (recomendado) `skills/trabalho-em-paralelo/ritmo-e-corte.md:45`: a frase "não está no meio de commit, envio ou junção" podia sumir sem teste quebrar. Estado: corrigido por `tests/config.json:643`. Sonda S1 refeita em cópia descartável (frase trocada por "que ele está parado"): `python3 -m unittest tests.test_forge.RegrasInviolaveis` deu `FAILED (failures=1)`, trecho `não está no meio de commit, envio ou junção`.
- A2 (recomendado) `agents/jarvis.md:38`: o apontamento "encerrar tarefa" para o `ritmo-e-corte.md` podia sumir sem teste quebrar. Estado: corrigido por `tests/config.json:247`, com regra e porquê em `tests/config.json:952`. Sonda S2 refeita (", encerrar tarefa" retirado): a mesma classe deu `FAILED (failures=1)`, trecho `ritmo-e-corte\.md` antes de abrir item novo, encerrar tarefa ou juntar na `develop``.
- Base sem mutação, no head `5c6180ef`: `Ran 3 tests ... OK`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `git`, a classe `tests.test_forge.RegrasInviolaveis` (uma por vez, por ordem do dono de hoje); a suíte inteira vale pelo CI do head `5c6180ef` (`gh pr checks 1193`, todos os checks verdes, a instalação de ponta a ponta incluída; só o `bateria (espera parecer)` pendente, à espera deste parecer). Varredura de segredos e de dependências não se aplica: o diff é só texto e configuração de teste.
