---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-une-principal
commit: 1ac21be9c23d76a2588ec90b793a2152892082e5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v052, as dependências se unem primeiro ao principal (E900.583, review E900.597)

## Parecer
Aprovado no PR 1926, sem achados.

- ci: 1ac21be9c23d76a2588ec90b793a2152892082e5 verde

afrouxamento real: não. O diff só troca a ordem de duas fontes de leitura em `unir_deps`. As funções que abrem, comparam e unem (`unir`, `unir_pastas`, `unir_arquivo`) não mudaram, nem a escolha da irmã, nem os tetos, nem o código de saída. A união continua sem gravar a marca `.forge-deps` e sem dispensar a instalação ou o `deps --selar`. Nenhum teste saiu nem perdeu asserção.

## O que o brief pediu para conferir
| Ponto | Conclusão |
|---|---|
| A troca cabe na decisão do desenho | Atendido. A linha de `unir_deps` é a da seção 3 do desenho da E900.580, e a árvore ficou fora, como ele decidiu. |
| A docstring diz o que o código faz | Atendido. O texto do módulo, o de `irma_da_uniao` e o de `unir_deps` dizem principal primeiro e irmã no que sobrar. O do módulo traz também o motivo da ordem. |
| O prazo e os tetos somados seguem valendo | Atendido. `inicio` é lido antes da escolha da irmã, e o mesmo valor limita a busca e as duas passadas. A contagem de entradas é uma só para as duas fontes. |

Com a ordem nova, quem fica sem tempo é a irmã, não mais o principal. O que já foi unido fica, e o resto continua próprio da cópia: perde-se ganho de disco, não conteúdo. O PR diz isso e traz critério de reversão para esse caso.

A irmã ainda é escolhida antes da passada, então uma busca lenta gasta do prazo do principal. Já era assim, e o desenho aceita com condição de reabertura.

## Os testes que já existiam
- **Valores de ordem:** 7 métodos mudaram, os mesmos da tabela do desenho. Em 6 deles, muda só a lista esperada de fontes, de irmã e principal para principal e irmã. A quantidade de fontes, os arquivos levados ao kernel e os avisos esperados são os de antes.
- **O teste renomeado:** `test_o_principal_e_a_primeira_fonte_e_o_unido_nele_nao_volta_na_irma` tem as mesmas quatro asserções da base, com o arquivo que difere agora no principal.
- **A asserção em teste próprio:** `test_so_o_que_difere_do_principal_vai_a_irma` confere de que fonte saiu cada chamada. É prova a mais: a lista de arquivos do teste renomeado não distingue a fonte.
- **As classes com a irmã na frente** não mudaram de comportamento. A ordem contrária é de propósito e está dita na docstring.

## O que rodei
- `tests.test_forge_copia_unir_deps` no head: 53 testes, OK.
- Junção simulada com o head do PR 1921 (`908a401c2310ddd2b54d4056537dedec56c045c9`), sem mudar a árvore: sem conflito.
- A suíte e a mutação são as do CI do head, incluído `tests/mutantes/v052-copia-une-principal.json`. Os mutantes declarados cobrem a volta da ordem antiga e a irmã fora da lista.

O diff tem 7 linhas novas em `bin/forge-copia`, um comportamento só, e traz o fragmento em `changelog.d/`.

Não repeti a medida de espaço nem a de tempo do autor. O ganho numa cópia real e o tempo numa máquina mais lenta seguem não verificados, como o PR declara.
