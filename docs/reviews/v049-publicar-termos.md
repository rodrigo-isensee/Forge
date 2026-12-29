---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-termos
commit: 813ffa6c9cbae5026880632aa04e7c5308a48070
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4266), PR 1901, o parecer publicar recusa texto com termo proibido

## Rodada 1 (E1.4266, head 813ffa6c)
Escopo: diff `3239cbb1..813ffa6c`, 1 commit, 4 arquivos: `bin/forge-check` (+34/-0), o teste novo, a spec de mutantes e o fragmento do changelog. Revisor: instância que não é a autora.

- ci: 813ffa6c9cbae5026880632aa04e7c5308a48070 verde
  - Run 52350722653: suíte 1 a 10 no 3.12, mutação da spec, verificações longas, instalação, passos e teto de pulados. Catraca: run 52351335297. Pendente, só a espera do parecer.
- Teste do diff: `python3 -m unittest tests.test_publicar_termos` dá `Ran 16 tests`, `OK`.
- Cinco sondas minhas sobre a classe do teste, com o `gh` falso; os resultados estão nos itens abaixo.

### O que o brief pediu
- **Fonte da lista:** correta. A lista e o detector saem de `PLUGIN`, a ferramenta que roda, e a lista de `refs/remotes/origin/develop` é somada, nunca posta no lugar. A referência vai por extenso, então uma branch local de nome parecido não a substitui. Da árvore e dos commits da branch revisada nada é lido. A referência é a do último `fetch` da cópia; se estiver velha ou faltar, vale a lista da ferramenta.
- **Ilegível recusa:** sim, para arquivo ausente, JSON quebrado, lista vazia ou de outro tipo, `tipo` desconhecido, falha do git e detector ausente ou com erro de sintaxe. Detector que falha com exceção fora da lista do `except` (sondei `NameError`) sai com rastro de erro, também sem chamada ao `gh`. Uma forma malformada escapa: está no A1.
- **Projeto não trava:** sim. Com outro `origin`, a função volta antes de ler lista ou detector, e o teste publica com termo e com a lista ilegível. Limite herdado: clone posto na área de cópias do Forge conta como Forge em `origin_do_forge`, com qualquer `origin`, e por isso é conferido (sondado). As cópias de um projeto ficam em `.forge/wt`, fora desse caso. `origin` ilegível também conta como Forge, mas ali o `publicar` já recusava por não achar o repositório do PR.
- **A prova do CI basta?** Sim. O job de mutação rodou sobre o merge do head com a `develop` (pais 8ba91a49 e 813ffa6c) e os 8 mutantes declarados morreram; a suíte passou nas 10 partes. É a mesma prova que a execução local daria, em máquina sem a carga. A PQ local do autor continua não cumprida, e este parecer não a dá por cumprida: só diz que ela não é necessária para o veredito do código.
- **Termo de stack fora:** o objetivo está cumprido. Ele trata de nome proibido em texto público, que é `termos_proibidos_hash`. `neutralidade_nucleo` guarda linguagem e framework no texto da fábrica, não sigilo, e a própria configuração ignora `docs/reviews/` e `docs/qa/`. `docs/security/` não está entre os ignorados: um parecer de segurança com termo de stack ainda pode ser publicado e só cair no CI. O corpo do PR declara o limite.
- **Tamanho:** 34 linhas de código, abaixo do teto de `R-REVIEW` (H1), e um comportamento.

afrouxamento real: não. O diff do `forge-check` só acrescenta linhas; a conferência nova vem antes das outras e só recusa, sem dispensar nenhuma delas quando passa. `tests/config.json`, o detector e a catraca não mudaram. A catraca pede o rótulo porque todo diff em `bin/forge-check` é mudança de controle (`R-CONFORMIDADE`), não porque algo ficou mais fraco.

### Leitura
- A recusa por termo sai sozinha e traz só o número da linha, para que outra violação não repita o trecho. O termo no frontmatter também é achado.
- Conferir linha a linha não perde nada em relação ao CI: o detector só casa par separado por um espaço, nunca por quebra de linha.
- A proteção vale quando a ferramenta instalada tiver este código; até lá, o `publicar` da cópia vigente segue sem a conferência.

## Achados
- A1 (recomendado) bin/forge-check:5182 · Entrada malformada que não quebra o detector passa calada: com `n` como texto ("6") na única entrada, o parecer com o termo foi publicado (reproduzido), e o PR diz que lista fora da forma recusa. Hoje as 12 entradas têm `n` inteiro ou par; conferir o tipo de `n` fecha.

## Parecer
Aprovado no head 813ffa6c. O A1 não devolve o PR.
