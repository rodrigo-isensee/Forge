---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-teste-unir-ordem
commit: 79b2695b5f9a39931b758e6e6e0ed5f0f0a34c93
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v052, teste da união sem depender da ordem da pasta (PR 1916, E900.531)

- ci: 79b2695b5f9a39931b758e6e6e0ed5f0f0a34c93 verde

## Parecer
**Aprovado, sem achados.** A causa apontada explica a queda, e o conserto fica só no teste.

afrouxamento real: não. As duas asserções antigas continuam iguais e agora são exigidas nas duas ordens de leitura, com uma terceira que confere a ordem. `bin/forge-copia`, as specs de mutação e a configuração dos testes não mudam.

### A causa explica a queda vista?
Sim, reproduzida. A falha simulada em `controle.txt` era limpa depois da primeira chamada de qualquer arquivo, e `unir_pastas` lê a pasta com `os.listdir`, sem ordenar. Com `grande.bin` lido antes, a falha sumia sem acontecer, `controle.txt` era unido na base e não ia ao principal: uma chamada em vez de duas.

| Teste | Ordem forçada | Resultado |
|---|---|---|
| da `develop` (Base-sha) | crescente | passa |
| da `develop` (Base-sha) | decrescente | cai na linha 510, `1 != 2`, a mesma queda do CI |
| do PR, arquivo inteiro (70 testes) | crescente | passa |
| do PR, arquivo inteiro (70 testes) | decrescente | passa |

A ordem da pasta na rodada do CI que caiu não foi registrada, como o PR diz. A prova é a mesma queda, na mesma linha, com a ordem forçada.

### O teste ainda pega o defeito que guarda?
Sim. Duas alterações no `bin/forge-copia`, numa cópia descartável, derrubaram o teste nas duas ordens:
- o arquivo que falhou na base passa a contar como unido: cai na contagem de `controle.txt`;
- o arquivo unido só no começo passa a contar como unido: cai na lista de chamadas de `grande.bin`.

### Está só no teste?
Sim: o diff tem `tests/test_forge_copia_unir.py` e o fragmento em `changelog.d/`.

### Testes e CI
- `tests.test_forge_copia_unir` no head, com a ordem real da pasta: 70 testes, OK.
- CI do head: concluído e verde, com as 10 partes da suíte, a instalação, a mutação e a catraca. Só resta pendente `bateria (espera parecer)`, que espera os pareceres.
