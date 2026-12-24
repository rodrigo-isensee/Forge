---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-2
commit: 289a25fba185a1a5eced06d1874fbb70edfed713
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-diario-mutantes-2 (E1.3818, PR 1717)

afrouxamento real: não. O diff só toca `tests/` e o changelog; nenhum mutante saiu nem foi isentado, os trechos `de` e `para` são os mesmos da base e o teste mudado só ganhou uma asserção.

## Achados
- A1 (recomendado) tests/mutantes/pn6-base-recusada.json:7 · o texto da guarda fala da base do dono e do `gerar`, mas o teste citado agora prova o Base-sha sem conferida no `entrega`; ajuste o texto, igual em tests/mutantes/placar.json:37

## Parecer
Aprovado.

### Cada spec cita o teste que prova a guarda?
Sim. A mutação do CI confirma que cada mutante morre; o motivo da queda foi conferido por leitura do código e do teste.

- `bin/forge-check:861` (conflito no changelog): negada a guarda, o arquivo em conflito é pulado e o parecer passa a valer com a linha a mais. O teste citado monta esse caso.
- `bin/forge-check:1035` (parecer sem base): negada a guarda, o arquivo mudado some da lista e o parecer passa a valer. O teste citado exige o motivo `desatualizado:`.
- `bin/forge-check:3323` (Base-sha como Desde), nas duas specs: sem a guarda, o `entrega` recusa com `--desde sem conferência anterior`; o teste exige rc 0 e a saída exata.
- `bin/forge-check:7386` (contagem), nos dois mutantes que zeram a conta, e `:7389` (limiar): a linha volta à ação fixa da classe, e o teste exige `reprovou` com o número do limiar.
- `bin/forge-check:7386`, no mutante que soma as classes: só a asserção nova (`tests/test_acao_da_reprovacao.py:101`) o derruba. A anterior confere só o começo `ação: jarvis: `, que os dois ramos têm.

Nos dois primeiros casos o teste cai por erro de tipo, porque a função devolve None. Não é outro motivo: None quer dizer "parecer vale", o resultado que a guarda impede. O `forge-mutante` registra `(erro)` e conta como morto. A forma do teste fica com o QA, como o PR pede.

### A descrição corrigida diz o que o código faz?
Sim, nas duas de `v0441-o1-acao.json`: a contagem de `:7386` serve aos dois ramos do limiar, e `:7389` manda ao Jarvis, pela recomendação, a classe que não é do dono. Ficou para trás a descrição do achado acima, que o PR não tocou: o texto antigo descrevia o teste removido. A prova é válida; só o texto engana quem lê.

### Provas
- Mutação do CI, run 51574640813: os quatro jobs das specs do diff verdes, com todos os mutantes mudados em `morreu`.
- Na máquina, o `forge-mutante` recusou por carga nas duas tentativas; nada rodou, e não apliquei mutante à mão.
- `bin/forge-mutante --conferir --base origin/develop`: o trecho de cada spec do diff está no lugar.
- Testes afetados no head: 31 verdes.
- Os nomes antigos dos testes não aparecem mais em nenhuma spec.

- ci: 289a25fba185a1a5eced06d1874fbb70edfed713 verde
