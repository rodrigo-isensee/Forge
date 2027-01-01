---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-aceite-pede-rotulo
commit: b1cc3612dede3752282ed40790353e21e2c6f2db
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052 E900.1383, aceite de risco pede o rótulo do dono (PR 2057)

Aprovado. A primeira rodada reprovou o head ec215b16d1370aa86f103bd01c1db004a828181e pelo A1, que está fechado. Resta o A2, só de texto, que vira cartão. A revalidação está no fim.

- ci: b1cc3612dede3752282ed40790353e21e2c6f2db verde
- afrouxamento real: não. Em relação à `develop`, a catraca pede o rótulo em mais casos e o derruba em mais casos, a lista do `bin/forge-changelog` ganha um item e a `R-SEGURANCA` fica igual. O rótulo é pedido porque `tests/catraca.py` é arquivo protegido.

Gatilhos: controles do Forge (`tests/catraca.py`; na primeira rodada, também `docs/regras/`).

## Achados
- A2 (recomendado) docs/security/_modelo.md:13 · não explorável: o modelo ensina a escrever o aceite e não avisa que o PR pede o rótulo do dono; o mesmo na cópia em `templates/projeto/`. Quem escreve só descobre na recusa da catraca, que barra. Só texto, sem caminho de ataque; cabe em cartão.

## Sondas
- S1 · head ec215b16d: PR de teste em que a pasta dos aceites não é uma pasta comum, sem rótulo · espera: rc=3, pede o rótulo · obtido: rc=0; leitura local do aceite True, leitura pelo commit False
- S2 · head ec215b16d: o mesmo, com a troca feita depois de o dono pôr o rótulo · espera: rc=3, o rótulo cai · obtido: rc=0; leitura local do aceite True, leitura pelo commit False
- S3 · head b1cc3612d: a mesma entrada da S1 · espera: rc=3, pede o rótulo · obtido: rc=3
- S4 · head b1cc3612d: a mesma entrada da S2 · espera: rc=3, o rótulo cai · obtido: rc=3
- S5 · head b1cc3612d: link já rotulado que troca de destino, na pasta dos aceites e nas duas de cima · espera: rc=3, o rótulo cai · obtido: rc=3 nos três

## Primeira rodada (ec215b16d)
Reprovada por um ponto da própria trava: ela cobria os arquivos da pasta dos aceites, mas não toda forma de a pasta existir. O resto da trava estava certo. O CI daquele head estava vermelho pelo tamanho do texto da regra.

**A1 (bloqueante, fechado na revalidação).** Severidade baixa. Quem abria um PR comum conseguia que a leitura local visse um aceite que o dono não rotulou. O ganho parava aí: a catraca do CI, o `forge-fechar` e o `parecer publicar` leem pelo commit (`bin/forge-check:1553`), e nas sondas essa leitura recusou. O ponto já existia na base.

### Quem lê o aceite depois
`aceite_do_usuario` (`bin/forge-check:1544`) é a leitura que decide se o aceite vale. Ela confere `pedido:`, `aceite: sim` e `commit:` igual ao do parecer; não confere quem escreveu nem o rótulo. Confia na pasta, e a garantia de que foi o dono vem do hook que impede agente de gravar ali e, agora, desta trava. Usam-na o `forge-check pr`, o `parecer publicar`, o `parecer delta` e a catraca.

### O que foi tentado e a trava segurou
Em repositórios descartáveis, com eventos e execuções falsos:
- pedem o rótulo: aceite novo, renomeado para dentro da pasta, renomeado dentro dela e arquivo do aceite trocado por link;
- passam sem rótulo e não valem como aceite em nenhuma leitura: outra caixa no nome da pasta, pasta ou arquivo de nome vizinho, aceite em outra pasta e aceite escrito dentro de um parecer. A caixa foi testada só em sistema de arquivos que a distingue;
- por testes do PR, rodados aqui: aceite mudado ou apagado, rótulo de outra conta, rótulo retirado e aceite trocado depois do rótulo.

### Saída da trava
Não há bloqueio sem saída: com o rótulo do dono depois do último envio, o PR passa; o envio que não toca o aceite mantém o rótulo; o aceite que já está na base não pede rótulo a quem não o muda.

## Revalidação (b1cc3612d)
Delta lido desde ec215b16d1370aa86f103bd01c1db004a828181e, sem o que veio da `develop` por merge.

- **A1 fechado.** `toca_aceite` (`tests/catraca.py:212`) reconhece o arquivo dentro da pasta dos aceites e também a própria pasta, `docs/security` e `docs` quando viram uma entrada só. A conferência do rótulo (`:1357`) e a do rótulo preso ao conteúdo (`:1787`) a usam. As sondas da primeira rodada passam a pedir o rótulo (S3 e S4). Além do link, submódulo e arquivo comum no lugar de cada uma das três também pedem o rótulo.
- **Terceiro ponto, `pareceres_do_pedido` (`tests/catraca.py:1735`).** Correto, e só aperta. A função lista os pareceres que podem mudar depois do rótulo; a pasta dos aceites trocada por link entrava nela e, por isso, trocar o destino mantinha o rótulo. Agora ela fica fora da lista (S5), e os pareceres do próprio PR continuam nela.
- **Parecer legítimo não derruba o rótulo.** Sondado com rc=0 para os pareceres de segurança, de review e de QA do pedido em três situações: parecer novo depois de um rótulo posto por workflow, parecer que já estava no PR e muda depois do rótulo, e parecer novo depois de um rótulo posto por aceite. Também passam: parecer depois de um link já rotulado, outro arquivo que muda com o link igual, e o merge que traz da base um aceite ou um link alheio.
- **A2 segue aberto.** A frase saiu da regra, que volta a ser igual à da `develop`, e o aviso não foi para o modelo.
- **Testes e mutantes do diff.** Nenhum teste nem asserção saiu. As duas specs antigas só acompanham a linha mudada, e a mutação das três specs está verde no CI do head.
- **Defeito novo:** nenhum encontrado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Nenhum aceite de risco foi criado, mudado ou apagado. Leitura do código e sondas locais, em repositórios descartáveis; nenhuma varredura externa.

Testes rodados na revalidação: `tests.test_catraca.AceitePedeRotulo`, `tests.test_catraca.RotuloSobreviveAoConteudo`, `tests.test_catraca.Protegidos` e `tests.test_changelog_guarda.AtaquesAosCaminhos`: 85 testes, verdes. As 20 sondas da primeira rodada foram repetidas e outras 28 foram feitas. Suíte inteira: CI do head.
