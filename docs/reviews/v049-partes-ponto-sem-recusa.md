---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-partes-ponto-sem-recusa
commit: 713db2e73da3c4d2c0699c16ecb961a51bd4f653
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (PARTES-PONTO-SEM-RECUSA, PR 1423)

Etapa E1.1715, brief v049-tech-lead-920, head 713db2e7, base 13b03f58. Primeira rodada. O cartão é H10-ENTREGA-GRANDE-EM-PARTES e a etapa do autor é E1.1684.

- ci: 713db2e73da3c4d2c0699c16ecb961a51bd4f653 verde

## Parecer
Aprovado. `chave_do_item` (bin/forge_tamanho.py:220) passa a recusar o item cujo último componente é `.` (`.`, `bin/.`, `./.`, `bin/./.`, `arquivo/.`), que o `normpath` transformava na chave da pasta ou do arquivo. A guarda fica antes do `normpath`. O que já saía pela barra no fim (`./`, `.//`) segue igual, e o ponto que não ocupa o componente inteiro (`bin/x.`, `bin/.oculto`) passa com a mesma chave. O PR faz o que o cartão pede, nem mais nem menos: 7 linhas de código num comportamento só, dentro do H1.

- Testes: a classe `PartesPontoSemRecusa` tem os ataques A1 a A5, vermelhos na base pelo commit 8d10a9f7, e um caso legítimo com subTest. Rodei `python3 -m unittest tests.test_forge_tamanho` no head: OK.
- Mutante: o T1 é o único da única linha de guarda nova. O `bin/forge-mutante` recusou rodar porque a máquina estava acima do teto de carga, então apliquei o T1 à mão (`if False:`) numa cópia em scratch: 5 falhas na classe (A1 a A5). O mutante morreu.
- Alcance: pela linha `arquivos:`, o `itens_da_linha` tira o ponto do fim antes de chamar a `chave_do_item`. Por esse caminho a guarda nova só é alcançada quando chamada direto, que é o contrato da função para o chamador do PR-3. Os testes conferem os dois caminhos. O furo vizinho (o `.` some sem recusa na linha) está fora deste item e o PR o registra como PARTES-PONTO-SOME-NA-LINHA.
- Regras de leitura do `praticas.md` que alcançam o diff (nomes, tamanho, duplicação, regras com ID): nada a apontar. O PR tem critério de reversão e fragmento em `changelog.d/`. Os commits estão limpos, em Conventional Commits.
