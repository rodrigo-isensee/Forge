---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro
commit: cd1b1fcb410567070178de83f350e3ab5aa0c955
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1731, leitura do git no controle, no decisor e no reuso da suíte, E1.3937)

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_controle.py`, `bin/forge_decisor.py`, `bin/forge-testes`, `scripts/suite-paralela.py`).

## Conclusão
Aprovado. O delta desde `7b2a250` só muda o mapa de testes e o teste dele, e fecha o achado que barrava. Reli também as três ferramentas neste head.

**As leituras das três ferramentas ficaram no caminho protegido?** Sim, as que o PR se propõe a mover: a comparação da pasta no controle, a leitura do parecer no decisor e o reuso do resultado verde da suíte passam por `git_neutro` (`bin/forge_controle.py:48`). Falha de leitura sai como código 1, sem recuo. O `add` e o `commit` do salvamento seguem no git comum de propósito (`R-VERIFY`), depois das recusas de antes. A resposta vale para esse escopo, não para toda chamada de git dos três arquivos.

**As isenções têm motivo verdadeiro?** Sim, as duas. A condição saiu das funções citadas e está no `git()` do `bin/forge-check:684`, onde a spec `v0480-d5-filtro-decisao-4.json` a prova.

**afrouxamento real: não.** O delta dá ao `forge_decisor` uma linha própria no mapa, com um teste a mais, e devolve aos outros cinco módulos o plano que tinham na base. Nenhuma regra, recusa ou limiar sai.

## Achados

## Sondas

## Achados anteriores
**A1 (linha do mapa): fechado.** `bin/forge-testes:232` vem antes da linha comum, e vale a primeira que casa (`bin/forge-testes:439`). O teste confere o plano exato do `forge_decisor` e, em separado, o dos outros módulos que já conferia.

## Provas executadas
- `test_controle_git_neutro`, `test_forge_controle`, `test_decisor` e `test_testes_tocados`, na minha cópia: 350 testes, OK, um pulado por limite do sandbox.
- CI deste commit (run 51625061146): as dez partes da suíte e as oito specs de mutação do diff verdes; pendente só a `bateria`, que espera parecer.

- ci: cd1b1fcb410567070178de83f350e3ab5aa0c955 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. O delta não toca dependência, workflow nem credencial. Li o delta e não vi segredo; não rodei varredor de segredos.
