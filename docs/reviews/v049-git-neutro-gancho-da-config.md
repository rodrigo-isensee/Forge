---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-neutro-gancho-da-config
commit: 05faae2918e56fdd0838e5cbc9b6820415060e1d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-git-neutro-gancho-da-config (PR 1725, E1.3914)

## Parecer
Aprovado. O único achado aberto, o A4, fechou com o mutante declarado, sem isenção e sem mudança de código. Nenhum achado novo.

- ci: 05faae2918e56fdd0838e5cbc9b6820415060e1d verde

Fora dessa linha fica a catraca, vermelha só pelo rótulo do dono, por dois motivos: `bin/forge-check` é arquivo protegido, e a contagem de pulos em `tests/` subiu de 41 para 43.

Delta lido: `3cde352f7..05faae291`. Fora os pareceres, muda só `tests/mutantes/v049-git-neutro-gancho-da-config-4.json`.

Achados anteriores:
- A4: fechado. A condição de `bin/forge-check:12171` tem mutante na spec 4, com o teste `test_submodulo_de_pasta_vazia_nao_recusa`. O teste passa no código e o mutante morreu na mutação do CI.
- A1, A2 e A3: seguem fechados; o código e os testes deles não mudaram.

afrouxamento real: não. O delta só acrescenta um mutante. No PR inteiro, nenhuma regra, bloqueio ou asserção existente saiu, e os pulos a mais vêm do teste novo, que só é pulado onde o git é anterior ao 2.54.

Perguntas do brief:
- O teste que pode ser pulado rodou no CI: git 2.56.1, parte 10/10 da suíte, 1336 testes, `OK`, 0 pulados.
- Leituras do git: o delta não acrescenta nenhuma, e as que este PR muda passam pelo caminho protegido.

Provas:
- `bin/forge-mutante --cobertura --base origin/develop`: rc=0, toda condição mudada com mutante declarado.
- Local: o teste do mutante novo, 1 caso, OK.
- CI do commit revisado: dez partes da suíte, teto de pulados, instalação e mutação das quatro specs verdes.
