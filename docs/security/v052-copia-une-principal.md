---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-une-principal
commit: 1ac21be9c23d76a2588ec90b793a2152892082e5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v052, E900.598 (PR 1926)

Aprovado, sem achados. No programa, o diff troca a ordem das duas fontes da união de blocos (`bin/forge-copia:932`) e ajusta os textos que diziam a ordem antiga. Nenhuma defesa mudou.

Gatilhos: nenhum da `R-SEGURANCA`; revisado a pedido, por mexer na ferramenta que cria as cópias.

- ci: 1ac21be9c23d76a2588ec90b793a2152892082e5 verde

## Achados

## Sondas

## Respostas às perguntas
1. **Alguma cópia ganha confiança na instalação de outra?** Não. O comando de instalação da própria cópia roda antes da união (`bin/forge-copia:975` a `:986`), e a união não grava a marca `.forge-deps` nem dispensa o `deps --selar`. Na sonda, o principal e a irmã tinham a marca e arquivos adulterados: a cópia nova ficou sem a marca, com o conteúdo da própria instalação, e o comando rodou uma vez.
2. **Escrever num arquivo de uma cópia muda outra ou o principal?** Não. Com blocos divididos de verdade, escrevi na cópia nova, no principal e na irmã, um de cada vez: os outros dois ficaram iguais.
3. **O principal na frente abre caminho novo?** Não. Ele já era fonte, e o caminho dele continua saindo do código (`principal_da_uniao`). Quem adulterar o principal ou a irmã só faz poupar menos disco, porque o kernel compara antes de unir.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Só a ordem das fontes mudou. Continuam iguais: não seguir link, a única chamada que compara, a abertura só para leitura, os tetos de 60 s e 200 mil entradas, a falha que só avisa e o código de saída. Nos testes, as asserções que mudaram seguem por igualdade exata, com a ordem nova, e entraram quatro testes.

O prazo de 60 s é um só para as duas fontes. Se acabar no principal, a irmã fica sem vez e a cópia ocupa mais disco, sem mudar conteúdo.

## Provas
Sonda com o `clone --instalar` do programa, uma stack falsa e a chamada real ao kernel, em pastas fictícias descartáveis. Os blocos divididos foram conferidos pelo endereço físico.

| Cenário | Resultado |
|---|---|
| Principal com um byte trocado num arquivo | esse arquivo se uniu à irmã; o outro, ao principal |
| Irmã adulterada, com arquivo a mais e a marca | tudo se uniu ao principal; nada da irmã chegou à cópia |
| Principal e irmã adulterados, os dois com a marca | nenhum bloco dividido; cópia com o conteúdo da própria instalação |
| Arquivo do principal trocado por link para fora | link não seguido; o arquivo se uniu à irmã |
| Pasta das dependências do principal trocada por link | não abre; aviso, e a irmã serve |

Nos cinco, conteúdo, modo, dono, inode, links e datas de modificação e de estado do principal e da irmã ficaram iguais depois da união.

- `tests/test_forge_copia_unir_deps.py`: 53 testes, `OK`, na cópia de revisão.
- Suíte e mutação das specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

Não verificado aqui:
- **Ganho de disco e tempo:** não refiz a medida; ela é a do PR, num projeto fictício.
- **Vários usuários e outros sistemas de arquivos:** as sondas rodaram com um usuário só, numa camada sobre xfs.

Ferramentas: leitura do diff, o teste do diff e a sonda acima. Varredura de segredos não rodada à mão. O diff não toca workflow, dependência nem credencial.
