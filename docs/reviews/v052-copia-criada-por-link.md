---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criada-por-link
commit: a9254f1e1dfd4c5c698385787e988a1c64db4c37
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, cópia com objetos de outra pasta (PR 1992, E900.1049)

## Parecer
Aprovado, sem achados. Revalidação: o código em ec5c5d51b5cbf03146f663206513b5722502d340 já estava aprovado (E900.1009); esta rodada leu só o que mudou desde ele.

afrouxamento real: não. O que muda no veredito vai num sentido só: a cópia cujos objetos não se conseguem examinar, que antes era liberada com o erro registrado, agora é recusada, e o erro segue registrado. A recusa da cópia que sumiu ou saiu da branch mantém a condição e o código de saída; muda só a ordem do texto.

- ci: a9254f1e1dfd4c5c698385787e988a1c64db4c37 verde

## Delta lido
`ec5c5d51b5cbf03146f663206513b5722502d340..a9254f1e1dfd4c5c698385787e988a1c64db4c37`, pelo `forge-check parecer delta`: `hooks/agentes.py`, `tests/test_agentes_copia_por_link.py`, `tests/test_testes_tocados.py`, as duas specs de mutação e o fragmento do changelog.

## O que foi conferido
- **Os erros que passam a recusar** (`hooks/agentes.py`, `problema_nos_objetos`): leitura que falha, conteúdo malformado e pastas fundas demais. A captura cita os três tipos e fica só em volta da leitura dos objetos; o erro fora dela segue a regra que o hook já tinha. Em sonda com pastas de verdade, 1.500 e 2.500 níveis recusam com o erro registrado, e 3 níveis passam sem erro.
- **A pasta que some durante a leitura não recusa:** o `tem_link` a trata como pasta sem link, antes de chegar à captura nova. O teste remove cada pasta entre a listagem e a leitura e confere que não há recusa nem erro registrado.
- **Cópias de hoje:** a função nova foi executada, só em leitura, nas 385 cópias da máquina: nenhuma recusada e nenhum erro.
- **A correção indicada resolve:** o teste recebe a recusa, renomeia a cópia, cria outra no mesmo caminho com o `forge-copia clone` de verdade, e o mesmo brief passa no disparo e na retomada.
- **Renomear em vez de limpar: de acordo.** O `forge-copia limpar --seco`, executado numa cópia desta branch, recusa porque o PR está aberto. Renomear guarda o commit e o arquivo ainda não enviados.
- **A cópia renomeada não fica sem dono:** o `forge-copia varrer` lista a pasta inteira e decide pela branch, pelo origin e pelo estado da cópia, não por ela ter o nome original. Encerrado o PR, ela sai se estiver limpa e com tudo na origem; senão fica, com o motivo na lista.
- **Mensagens inteiras:** no pior caso (56 caracteres de caminho e 40 de branch), as duas têm 194 e 193 caracteres, dentro do limite de 200; a correção no fim do texto não é cortada.
- **Testes:** `tests.test_agentes_copia_por_link`, 20 testes, OK; `tests.test_agentes_copia_some`, que cobre a mensagem reordenada, 27 testes, OK. As duas specs de mutação, com as guardas novas declaradas, passaram no CI. O `tests/test_testes_tocados.py` só acrescenta o módulo ao mapa do `bin/forge-copia`.
- **Integração:** `git merge-tree` com a develop em 6435b0994cb6b2b3548c2bc5822642bf4af38316 sai 0, sem conflito.

Check pendente no head: só `bateria (espera parecer)`, que espera este parecer.
