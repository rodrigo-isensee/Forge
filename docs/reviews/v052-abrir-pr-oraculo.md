---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-oraculo
commit: 77777175036280ed620215399d86d2d36a3b203d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052 (E900.124), o oráculo fora do brief barra a abertura do PR (PR 1751)

## Achados
- A1 (recomendado) bin/forge-abrir-pr:167 · a alternativa `tests/test_` do `aceito` repete o que o `escopo_declarado` já decide com a raiz: sem ela, os testes pelo comando seguem verdes. Retirá-la deixa uma fonte só da regra; muda um caso: teste apagado fora do brief vira falta, como no `entrega`.
- A2 (recomendado) tests/test_forge_abrir_pr.py:538 · os testes diretos chamam `fora_do_brief` sem `raiz` nem `mb`, forma que o comando nunca usa; por isso a troca que apaga a alternativa só cai neles, e nenhum teste pelo comando a prova. Some junto com o A1.

## Parecer
Aprovado. Afrouxamento real: não. Comparado com a develop, o único efeito é uma recusa a mais; nenhum arquivo antes recusado passa a ser aceito.

- ci: 77777175036280ed620215399d86d2d36a3b203d verde

### 1. Lugar e forma
O lugar está certo: `fora_do_brief` é a única função que decide as faltas `brief:`, e a causa estava na expressão dos sempre aceitos, que vencia a recusa do `escopo_declarado`. A mudança é uma linha de lógica, com o oráculo declarado ainda aceito pelo brief. Há uma forma mais simples, no A1: apagar a alternativa em vez de abrir exceção nela. Não bloqueia, porque o comportamento pedido está correto e provado.

### 2. Mutantes
Os dois jobs de mutação do CI (`tests/mutantes/v048-abrir-pr-arquivos.json` e `tests/mutantes/v052-abrir-pr-oraculo.json`) estão verdes. Para ver o motivo da queda, apliquei as três trocas em cópias descartáveis e rodei as classes `ForaDoBriefDireto`, `ArquivosDoBrief` e `RealinhadoComoNoEntrega`, com o gh falso dos testes:

- Spec da v048, "teste aceito só direto em tests/": segue provando a guarda dela. A troca só muda `[^/]+` por `.+`, e o teste cai porque `tests/test_dir/b.py` deixa de ser acusado, a única diferença.
- Spec nova, sem a exclusão do oráculo: cai pelo motivo certo, na função (lista vazia no lugar da falta) e pelo comando (o PR falso seria aberto).
- Spec nova, sem a alternativa inteira: cai porque `tests/test_a.py` e `tests/test_oraculos.py` viram falta, que é a guarda declarada. Só cai na chamada direta; ver o A2.

### 3. Regra repetida
Basta para este item. Cada lado tem o seu teste e o seu mutante: aqui, os deste PR; no `bin/forge-check`, `tests/test_conf_escopo.py` e a guarda do oráculo em `tests/mutantes/v048-grupo-d-escopo-entrega.json`. Se um lado afrouxar, o teste dele cai. O que nenhum teste pega é um caminho novo do portão incluído só no `forge-check`: o `forge-abrir-pr` seguiria aceitando-o, e a falta voltaria a aparecer só na entrega, que continua barrando. O A1 fecha isso sem teste de igualdade.

### 4. Corpo do PR e fragmento
Dizem o que o código faz: oráculo fora do brief é falta e o PR não é criado, declarado passa, os outros testes seguem aceitos. São três testes novos e dois mutantes, como descrito. O corpo declara que os mutantes não rodaram na máquina do autor; o CI supre essa prova. O fragmento traz uma entrada em Corrigido, com a etapa.

### Provas
- `python3 -m unittest tests.test_forge_abrir_pr.ForaDoBriefDireto tests.test_forge_abrir_pr.ArquivosDoBrief`: 13 testes, OK.
- `gh pr checks 1751`: suíte 1 a 10, mutação, instalação, catraca e bateria (passos, verificações longas, python 3.14) em pass; pendente só a bateria que espera parecer.
