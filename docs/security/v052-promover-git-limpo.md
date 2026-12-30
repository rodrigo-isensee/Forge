---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promover-git-limpo
commit: 41d82c314b2b72520a90c25b46445752a99707b2
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, etapa E900.966 (PR 1987)

Gatilhos: controle do Forge (script da promoção, chamado pelo hook de portão)

- ci: 41d82c314b2b72520a90c25b46445752a99707b2 verde

Resumo: a mudança fecha quase tudo o que a config da cópia trocava na promoção, e a cópia parcial para antes de qualquer busca. Falta um caso na busca do modo completo; o modo de conferência, que o hook usa, não faz busca e não é alcançado.

afrouxamento real: não. O script passa a aceitar menos: menos ambiente herdado, menos config da cópia e nenhuma busca de objeto na leitura. O caso do A1 já existia na base. Os dois mutantes que saíram cobriam trecho que deixou de existir, e os testes deles seguem.

## Achados
- A1 (bloqueante) scripts/promover-homolog.py:409 · na busca do modo completo, uma config da cópia ainda troca o remoto lido e faz rodar programa definido por ela, com saída 0. Já existia na base; o critério da etapa pede que nenhuma config da cópia o faça. Reproduzido.

## Sondas
- S1 · promoção completa em cópia de brinquedo, com o origin no endereço do Forge e o remoto da busca trocado pela config da cópia · espera: rc=1, sem rodar programa · obtido: rc=0, o programa da cópia rodou

## Detalhe dos achados
**A1.** Severidade média: exige escrita na config da cópia de quem promove; não há caminho remoto, e o PR e os checks seguem lidos do GitHub. Correção mínima: a recusa que já existe para a cópia parcial (`scripts/promover-homolog.py:104`) recusa também essa config, com teste nas formas https, ssh e local; conferida numa cópia do código, a sonda passa a sair com 1 sem rodar programa. Corrigir no `git()` comum também serve e alcança as outras ferramentas. Esforço P. Dono: autor do PR. O detalhe foi entregue no relatório.

**Conferido sem achado:**
- Uma config da cópia por vez, na promoção completa e na conferência, com remoto https (com e sem senha), ssh e local: programa de ssh, programa remoto, ajudante e pergunta de credencial, ganchos, monitor de arquivos, apelidos, transporte próprio, manutenção automática, config incluída e a da árvore de trabalho. Nenhum programa rodou; na base, parte deles roda.
- Cópia parcial: para nos três modos sem buscar objeto (`tests/test_promover_git_limpo.py`, 7 testes verdes, e sonda própria).
- Falha fechada: sem o git comum, com prazo vencido ou com código diferente de 0, para (`scripts/promover-homolog.py:92` a `97`). A mensagem não mostra o endereço nem a credencial.
- Endereço do `origin`: este script não usa a forma `REMOTO`. Não herda o conserto do PR 1986 nem precisa dele no modo de conferência, porque o hook confere o endereço antes de chamá-lo.
- Com os PRs 1986 (`12486b454`) e 1987 juntos, a junção é limpa e o hook da promoção não rodou programa da cópia em nenhum caso, nem na cópia parcial.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff, o módulo de teste novo e sondas locais em repositório e remoto descartáveis, comparadas com a base; suíte e mutação são as do CI.
