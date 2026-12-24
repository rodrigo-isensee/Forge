---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-neutro-gancho-da-config
commit: 05faae2918e56fdd0838e5cbc9b6820415060e1d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (E1.3915, PR 1725), segunda volta

Gatilhos: arquivo de controle do Forge (`bin/forge-check`), execução de programa vindo da configuração da cópia lida.

afrouxamento real: não. O delta só acrescenta um mutante; nenhuma regra, guarda ou asserção sai. Os dois motivos da catraca são o arquivo protegido e um teste novo que é pulado onde o git é antigo; nenhum teste existente ganhou pulo.

Aprovado: o único achado aberto fechou, sem isenção e sem mudança de código. Nenhum achado novo.

- ci: 05faae2918e56fdd0838e5cbc9b6820415060e1d verde

Fora dessa linha ficam a catraca, que espera só o rótulo do dono, e a bateria, que espera os pareceres.

Achados anteriores:
- A4: fechado. A condição de `bin/forge-check:12171` tem mutante declarado em `tests/mutantes/v049-git-neutro-gancho-da-config-4.json`, e ele morreu na mutação do CI. A sonda S3, refeita, não acusa mais condição sem mutante.
- A1, A2 e A3: seguem fechados; o código e os testes deles não mudaram.

Delta lido: `3cde352f7..05faae291`. Fora os pareceres, muda só a spec de mutantes; nada em `bin/` nem em `hooks/`.

Promessa do PR: o git de leitura ignora mais programas definidos na cópia lida, e o código faz isso.

Provas:
- Local: `tests.test_git_neutro`, 43 testes, OK, 1 pulado (git 2.53).
- CI do head (run 51611048699): as dez partes da suíte, o teto de pulados e a mutação das quatro specs verdes. O `test_git_neutro` rodou na parte 9, com 0 pulados e git 2.56.1: o caso que só vale no git novo foi exercitado. O parecer anterior citava a parte 7.
- Catraca (run 51611090987): duas linhas, arquivo protegido e pulos de 41 para 43.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e testes locais em repositório descartável.
