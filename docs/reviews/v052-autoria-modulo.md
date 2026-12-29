---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-modulo
commit: 763b1580f3438d4c49d8c4cfcfaf6e79562c9531
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v052, PR 1915 (E900.523, parecer da E900.536)

## Achados
- A1 (recomendado) hooks/_autoria.py:39 · se o arquivo termina sem fim de linha (gravação anterior cortada, como em disco cheio), a linha nova cola na partida: `gravar` devolve True e `ler` não devolve o registro. Reproduzido. Sugestão: começar a linha com fim de linha quando o último byte não for um.

## Parecer
Aprovado, com uma recomendação. O módulo grava e lê o registro de autoria num lugar só, entra sem uso e não muda o comportamento de hoje.

afrouxamento real: não. Nenhum controle fica mais fraco: a lista protegida da catraca só ganha dois itens, nenhum teste ou mutante saiu, e quem grava e quem lê a autoria hoje segue com o mesmo código.

### As perguntas do brief
**1. Alguém importa o módulo?** Não. A busca no repositório só o acha nos testes, nas listas de mutantes, no índice gerado, no fragmento e na lista da catraca. Um teste barra o uso em `hooks/` e `bin/`, e exige um mínimo de arquivos lidos, para não passar vazio.

**2. As três funções servem aos usos seguintes sem mudar de forma?** Sim.
- `gravar(base, registro)` aceita os campos que o hook já grava, inclusive `raiz` (sondado com acento), impõe a `base` do argumento e devolve False nas recusas, sem derrubar o hook.
- `ler(base)` devolve a lista de registros, a forma que o `forge-check` já usa, e separa "sem a pasta da máquina" (`None`) de "sem registro" (`[]`). Quem chamar decide o que cada caso exige.
- `arquivo(base)` devolve só o nome, não o caminho. Basta para o uso previsto, porque quem abre o arquivo é o próprio módulo.
- Para os testes de quem for usar: `gravar` segue `FORGE_MAQUINA`, `ler` não, de propósito. Com a pasta acima de `FORGE_MAQUINA` ausente, `gravar` devolve False em vez de criá-la.

**3. A lista protegida ganhou só os dois módulos?** Sim: `hooks/_autoria.py` e `hooks/_maquina.py`, numa linha. O teste da catraca passou a cobrir os dois.

### Código
- Cada nível é aberto a partir do anterior, sem seguir link, com tipo, dono e modo conferidos no descritor já aberto. Não há intervalo entre conferir e usar.
- O módulo não duplica o `_maquina.py`: usa dele o caminho e a conferência das pastas acima. `ler` não o importa, então não depende do ambiente de quem chama.
- São 106 linhas de módulo e uma na catraca, dentro do teto, com um comportamento só. Nomes e tamanho das funções estão bons.
- O A1 não bloqueia: depende de uma gravação interrompida, o código atual do hook tem o mesmo limite, e o efeito é um registro a menos, nunca um a mais.

### Provas
- `python3 -m unittest tests.test_autoria_maquina` na cópia de revisão: 21 testes, `OK`.
- `python3 -m unittest tests.test_catraca.PoliticaDeConformidade`, a classe que o diff toca: 27 testes, `OK`. O resto do arquivo fica com o CI.
- Sondas com casa fictícia: 50 gravações e leituras seguidas não deixam descritor aberto; `.forge` no modo padrão vale; com escrita do grupo, não grava.
- `forge-mutante --cobertura --base`: toda condição mudada tem mutante declarado. Os três jobs de mutação do CI estão verdes.
- Checks do commit revisado: concluídos e verdes. Pendente, só o que espera o parecer; pulados, os jobs só do push na develop e a cobertura informativa.

- ci: 763b1580f3438d4c49d8c4cfcfaf6e79562c9531 verde
