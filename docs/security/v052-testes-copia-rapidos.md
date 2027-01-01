---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-copia-rapidos
commit: 2386efb52e1191e713ae65f0b44da9dea6718e33
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, E900.1529 (PR 2060)

Aprovado, sem achados; nada precisa mudar. O PR só toca testes, a spec de mutação, um documento e o fragmento do changelog. O `bin/forge-copia` não muda.

Gatilhos: nenhum (parecer pedido pela classe C, por tocar o apoio dos testes).

- ci: 2386efb52e1191e713ae65f0b44da9dea6718e33 verde

## Achados

## Sondas

## Respostas às perguntas do brief
1. **Outro usuário ou outro processo pode trocar o bytecode?** Outro usuário, não: a pasta tem nome sorteado, é criada pelo próprio processo de teste e só o dono entra nela (`tests/apoio_forge_copia_rapido.py:43`; modo 0700 medido). Cada processo de teste cria a sua e a apaga no fim (`:44`; conferido). Um processo do mesmo usuário poderia trocá-lo, mas ele já pode editar o próprio teste e o script: não ganha nada com isso, então não é achado.
2. **O bytecode pode ser de outra versão do script?** Não. O filho compara os bytes do script pedido com os da compilação e, se diferem, compila o script pedido (`:25-33`). A cópia alterada com a mesma data e o mesmo tamanho rodou a versão alterada.
3. **A árvore devolvida pode cair em lugar de outro?** Não. O caminho se repete entre os testes da classe, mas a criação da pasta falha se ele já existir, e ela nasce só do dono (`:89`). A cópia guardada também fica em pasta sorteada (`:81`). A remoção não muda o modo do alvo de links (`:63-70`).
4. **A prova da limpeza e da cópia segue sobre o comando real?** Sim, em dois níveis:
   - O lançador executa o código do próprio `bin/forge-copia`, num processo filho, com os mesmos argumentos, ambiente e pasta. Nada da limpeza é simulado por ele.
   - O arquivo do comando segue lançado diretamente onde os testes já o faziam à parte: a promoção de esperas de verdade (`tests/test_forge_copia_deps.py:1509` e `:2017`), clones (`:1456`, `:2420`, `:2619`) e o `varrer --selar --seco` (`:1008`). Em `tests/test_forge_copia.py`, que o PR não toca, `limpar` e `varrer --apagar` seguem carregando o arquivo do disco (`:53-54`).
5. **Algo antes recusado passa a ser aceito?** Não. Nenhuma linha com asserção muda nos dois módulos, e o número de testes é o mesmo da base: 140 e 174.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhum controle, recusa, teste ou asserção sai, e o programa testado é o mesmo. Duas diferenças de teste, sem efeito em controle: parte das chamadas entra pelo lançador, e não pelo arquivo; e o nome sorteado da espera preparada se repete entre os testes de uma classe, dentro de uma rodada.

## Provas
- Sonda do lançador contra o comando direto, em cinco chamadas (ajuda, sem argumento, `clone` sem destino, `limpar` de caminho inexistente e opção desconhecida): código de saída, saída e erro iguais.
- `test_forge_copia_deps` (174 testes) e `test_forge_copia_varrer` (140 testes): `OK` na cópia de revisão. Depois deles não ficou pasta de bytecode nem de preparo.
- Suíte e mutação da spec do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a sonda acima e os dois módulos de teste do diff. Suíte e mutação só no CI.
