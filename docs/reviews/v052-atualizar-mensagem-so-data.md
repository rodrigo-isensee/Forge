---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-mensagem-so-data
commit: f4bbf646a3dd8cfde94d63c0af649aed407d2e37
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1779 (E900.288, parecer da E900.307)

## Parecer
Aprovado, sem achados. Muda só o texto da recusa quando todo arquivo dado por mudado passa por filtro do projeto e mantém o tamanho e o modo do índice. A decisão de recusar continua a mesma.

afrouxamento real: não. Comparado com a develop, os dois comandos só escolhem o texto depois de já terem decidido recusar, e saem com os mesmos códigos (1 no `forge atualizar`, 2 no `forge-upgrade`). A leitura de estado não mudou, o filtro do projeto continua sem rodar, e nenhum teste ou mutante saiu.

### As perguntas da ordem
**1. A mensagem nova só aparece quando o `git status` sai limpo e a atualização recusa?** Não só: aparece também numa troca real do mesmo tamanho e modo em arquivo com filtro, em que o `git status` lista o arquivo. Sem rodar o filtro, os dois casos não se distinguem, e o corpo do PR declara isso. O texto cobre os dois: se sair limpo, repetir; se listar arquivos, salvar ou pôr de lado. Por isso não é defeito.

**2. As outras recusas seguem com a mensagem antiga?** Sim. Tamanho, modo, apagado, novo, no índice, arquivo fora do filtro e data junto de outra mudança têm teste, pelo `main` dos dois comandos. A leitura que falha dentro da condição também volta à mensagem antiga.

**3. Nenhuma recusa saiu?** Nenhuma. A condição nova só é consultada dentro do ramo que já recusa, e os dois textos terminam na mesma saída.

**4. O corpo bate com o diff?** Sim: a condição, os dois textos, o motivo de `bin/forge_versoes.py` entrar, os 38 testes, os 13 mutantes e as 55 linhas conferem. O corpo diz que os mutantes não rodaram na máquina do autor; a mutação do CI está verde.

### As perguntas do brief
- **A leitura por NUL cobre todo uso da lista de arquivos?** Sim. `check-attr`, `ls-files --stage` e `ls-files --debug` usam `-z`, e o estado já vinha assim. O arquivo do teste tem espaço e acento.
- **A catraca que virou falta esconde outro erro?** Não se aplica: o diff não toca a catraca.
- **A âncora mudada do mutante antigo ainda prova o mesmo?** Não se aplica: nenhuma lista antiga foi editada. A extração de `_filtrados` só moveu o código, e o trecho das listas antigas segue no lugar.

### Código
A condição fica num lugar só, usada pelos dois comandos. `_filtrados` saiu de `_intactos_no_indice` sem mudar o comportamento e evita a duplicação. Nomes e tamanho das funções estão bons.

### Provas
- `python3 -m unittest tests.test_atualizar_git_neutro` na cópia de revisão: 38 testes, `OK`.
- Sondas em repositório de brinquedo, pelos dois comandos: só a data, a mensagem nova, e a atualização deixa de recusar depois do `git status`; troca real do mesmo tamanho, a nova; data num arquivo e tamanho em outro, a antiga; elo simbólico trocado, a antiga. A mensagem nova não citou `desfazer` em nenhuma.
- `forge-mutante --conferir --base`: os trechos no lugar, código 0. `--cobertura`: toda condição mudada tem mutante declarado.
- Checks do commit revisado: concluídos e verdes, com a mutação da lista deste PR. Pendente, só o que espera o parecer; pulados, os jobs só do push na develop e a cobertura informativa.

- ci: f4bbf646a3dd8cfde94d63c0af649aed407d2e37 verde
