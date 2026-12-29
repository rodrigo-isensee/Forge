---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-teste-unir-ordem
commit: 79b2695b5f9a39931b758e6e6e0ed5f0f0a34c93
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v052, E900.532 (PR 1916)

Aprovado, sem achados. O diff muda um teste e acrescenta o fragmento do changelog; `bin/forge-copia` não muda. O resultado do teste deixou de depender da ordem de leitura da pasta, e ele continua exigindo o mesmo comportamento.

Gatilhos: nenhum.

- ci: 79b2695b5f9a39931b758e6e6e0ed5f0f0a34c93 verde

## Achados

## Sondas

## Respostas às perguntas
1. **O teste ainda exige a falha na base e a segunda passada no principal?** Sim. `controle.txt` precisa de duas chamadas (`tests/test_forge_copia_unir.py:520`): a que falha na base e a do principal. Sem a falha na base, o arquivo seria unido ali, haveria uma chamada só e o teste cairia. `grande.bin` precisa dos dois trechos, duas vezes (linhas 518 e 519).
2. **Alguma asserção ficou mais fraca?** Não. As duas que existiam seguem por igualdade exata, com os mesmos valores, e agora valem em cada uma das duas ordens. Entrou uma terceira (linha 517), que confere pela primeira chamada que a ordem pedida aconteceu.
3. **O teste passou a esconder algum defeito?** Não. A falha simulada só acaba na chamada do próprio `controle.txt` (linhas 507 a 509). A troca da leitura da pasta só ordena os nomes, sem tirar nem acrescentar nenhum, e é desfeita ao fim de cada passada.
4. **O diff toca segredo, rede, permissão ou arquivo fora da pasta temporária do teste?** Não.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma regra, trava, exceção ou teto muda, nenhuma asserção saiu e nenhum teste passou a ser pulado. O teste ficou mais exigente, porque cobre as duas ordens.

## Provas
- Teste da base do PR, com a ordem forçada: passa na crescente e cai na decrescente com `1 != 2`, a queda descrita no PR.
- Arquivo inteiro do PR, com a ordem forçada: 70 testes, sem falha, erro nem pulado, na crescente e na decrescente. Sem forçar a ordem: 70 testes, `OK`.
- Quebras deliberadas, em cópias descartáveis; o teste novo caiu nas duas ordens em todas:
  - o arquivo que falhou na base conta como unido;
  - o arquivo unido só no começo conta como unido;
  - a falha simulada na base é retirada do teste.
- Suíte e mutação: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e as sondas acima. Não verificado: a ordem real da pasta na rodada do CI que caiu, que não foi registrada.
