---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-busca-head
commit: 62283f8876ccc5097a8d3a1e250709151fef8288
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4327), PR 1910, publicar parecer busca o head que falta e diz a causa certa

## Rodada 1 (E1.4327, head 62283f88)
Escopo: diff `6430cd18..62283f88`, 3 commits, 8 arquivos: `bin/forge-check` (+10/-4), três arquivos de teste, três specs de mutantes e o fragmento do changelog. Revisor: instância que não é a autora.

- ci: 62283f8876ccc5097a8d3a1e250709151fef8288 verde
  - Run 52380347232: suíte 1 a 10 no 3.12, mutação das três specs do diff, verificações longas, instalação, passos e teto de pulados. Catraca: run 52380371891. Pendente na leitura, só a espera do parecer e a do rótulo.
- Teste local, só o módulo que o brief permite: `python3 -m unittest tests.test_publicar_ancestral` dá `Ran 11 tests`, `OK`. O arquivo novo de testes e a mutação valem pelo CI.

### O que o brief pediu
- **Asserção trocada em `tests/test_autoria_clone.py:230`:** é a mudança pedida, não perda de cobertura. No teste, o clone forjado não tem o head do PR, e "não é ancestral" era justamente o texto falso que o item corrige. O texto novo é mais específico: cobra também o sha do head. Seguem conferidos o código 1, o prefixo da recusa, a ausência de "autoria:" e nada publicado. O texto "não é ancestral" continua cobrado onde é verdadeiro, em `test_historia_reescrita_mantem_o_texto`, com o head trazido pela busca e já presente.
- **Spec `tests/mutantes/v049-publicar-ancestral.json`:** a guarda é a mesma. O mutante ainda troca por `if False:` a condição que decide buscar o head ausente, com a mesma descrição e o mesmo teste; mudou só a linha seguinte, usada para localizar o trecho. No CI, a mutação dessa spec passou. A saída da lista de arquivos do autor era necessária: sem ela, a spec não acharia o trecho.
- **Busca de 30 s para 5 s:** basta no que medi. Com a carga da máquina em 23, três buscas reais no `origin`, com as mesmas opções, levaram 0,88 s, 0,71 s e 0,89 s; foram buscas pequenas, o caso típico de um commit de parecer. Quando não basta, o prazo vencido vira a recusa do head ausente, sem rastro de erro e sem nada publicado, e manda rodar `git fetch origin`, que não tem prazo. Depois dele o head está na cópia e o publicar nem busca. O custo é um comando a mais, nunca um aceite errado.
- **A catraca:** a regra é `R-CONFORMIDADE`, "mudança em bin/forge-check", a única violação ao rodar `tests/catraca.py` no diff. Ela vale para todo diff nesse arquivo. O aviso sobre a asserção trocada não barra e está respondido acima.
- **Tamanho:** 10 linhas novas no código, um comportamento (`R-REVIEW`, H1).

afrouxamento real: não. O único caso que passa a ser aceito é o head que faltava na cópia e agora chega pela busca, e ele passa pela mesma conferência commit a commit, contra o sha que o `gh` devolveu, nunca contra a ponta trazida. É o que já passava com a busca à mão. `e_ancestral`, `fora_de_parecer`, a catraca e `tests/config.json` não mudaram. A busca passa a usar a config de rede do usuário e do ambiente, mas isso só muda de onde vêm os objetos: o sha decide.

### Leitura
- Os requisitos escritos antes do código (E1.4304) estão atendidos: branch como ref completa, comando sugerido fixo, prazo vencido em recusa e cópia rasa sem aceite.
- Na cópia rasa, o motivo só troca quando o commit revisado está fora da história visível; com código no intervalo, a recusa segue apontando o commit.
- Sem conflito com a `develop` em 9464fd2f (`git merge-tree`).

## Achados
- A1 (recomendado) bin/forge-check:4387 · A busca antiga não perguntava senha; esta pergunta. Num terminal, com origin http que pede credencial e sem ajudante, sai "Username for" e a recusa vem em 5,1 s (reproduzido com servidor local). Falha fechada. `GIT_TERMINAL_PROMPT=0` pelo `ambiente` do `git()` fecha.

## Parecer
Aprovado no head 62283f88. O A1 não devolve o PR.
