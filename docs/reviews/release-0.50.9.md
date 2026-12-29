---
tipo: review
contrato: 1
pedido: release-0.50.9
branch: melhoria/release-0.50.9
commit: a5e93b0ab244345f48caccf2b3c6822962d31315
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: leva da 0.50.9 contra a main (release-0.50.9 E2.1)

Lido o diff de `bin/`, `hooks/` e `scripts/` de origin/main (60876cdca90aba802017d503463a2b02fcc99edd) até o `commit:`, a marca, o corpo do PR 1838 e os testes que a catraca aponta. Cada PR já tem parecer próprio; aqui se julga o conjunto.

## Achados
- A1 (recomendado) hooks/parecer.py:996 · A conferência da promoção tem 30 s no hook. Medida aqui duas vezes nesta leva, com carga de 17 a 20 em 4 núcleos: 26,2 s e 29,2 s, contra os 15,5 s do comentário. Mais carga e o `gh pr ready` da promoção é recusado por prazo; a recusa é segura, e repetir com a máquina livre resolve.

## Parecer
Aprovado. Nenhum bloqueante: não achei, no conjunto, nada que quebre quem atualiza ou perca dado fora do que o dono aceitou.

### Como os PRs se juntam
- **Limpeza das cópias (#1805, #1824, #1832, #1833):** os quatro mexem na mesma função, `sujeira`. A releitura do #1833 repete o status com as exceções do #1824 e do #1832, então o registro e o parecer já enviado não voltam a segurar a cópia, e o que foi escrito durante a consulta segura. A config do #1805 é lida antes do status nas duas passadas.
- **Sobra de git interrompido (#1834, #1835) e base do histórico (#1821):** a limpeza acha a base pela mesma função que a cria, nos dois modos, e só com a trava dela na mão. Não muda o destino de nenhuma cópia.
- **Dependências (#1820, #1822, #1823, #1831):** o brief manda `--instalar`, a primeira cópia deixa a espera e o atalho a promove. O `.gitignore` novo da pasta de esperas não conta como espera, nem no atalho nem na promoção.
- **Promoção (#1807, #1827):** o hook passa a homolog lida do remoto pelo `--homolog`, que o script aceita, e os dois leem os objetos sem substituição. O custo somado está no A1.
- **Abrir, atualizar, salvar e voltar (#1811, #1815, #1818, #1825, #1826, #1828):** trechos separados. A falha da branch automática do #1825 não entra mais no aviso de versão parada.

### Sondas do conjunto
Projeto de brinquedo, `forge-copia limpar` do `commit:`, cada cópia com cinco registros, bytecode e um parecer já enviado:
- Só com isso, a cópia passa pela conferência de limpeza inteira e para só na leitura do PR, que o brinquedo não tem.
- Com mais uma destas coisas, fica, com motivo na tela (o aninhado sai como arquivo novo, e o `git replace`, como commit fora da origem): parecer diferente, outro nome em `.forge/run/`, `.env`, commit local, stash, filtro na config, repositório aninhado, commit escondido por `git replace`, marca no índice. Nove de nove.

### Marca
- Contra a develop em 4609186391569abcc9a4f82e0c175447982ee6c3 mudam só o `CHANGELOG.md`, as duas `plugin.json` e os 23 fragmentos apagados. Nenhuma linha de código.
- As 28 entradas dos fragmentos estão na seção 0.50.9 (comparadas por script). Só duas mudaram de texto, as que o corpo diz (#1742 e #1826), e o resto do `CHANGELOG.md` é igual.

### Corpo do PR 1838
- Os 23 PRs do corpo são os 23 do git. A tabela das regras afrouxadas bate com o diff e com a ordem do dono de cada uma.
- As sete violações e os 13 testes são os que a catraca dá aqui.
- O aviso sobre a limpeza ao fechar com um programa aberto está no corpo; o conserto fica para a próxima versão, por ordem do dono.

## Regras afrouxadas da versão
- afrouxamento real: sim

| PR | O que afrouxa | Ordem do dono | Rótulo no PR | Confere com o diff |
|---|---|---|---|---|
| #1742 | a conferência da árvore nos testes deixa de reprovar em nove situações; mudança em arquivo segue reprovando | 26/12 18:14, aceite das nove | não | sim |
| #1807 | o agente tira do rascunho o PR `promocao/<versão>`, só com a conferência aprovada; o merge segue recusado | 25/12 22:14 | sim | sim |
| #1824 | a limpeza apaga a cópia terminada em que só restam seis registros de `.forge/run/`, que se perdem | 26/12 12:53 | sim | sim: seis nomes exatos |
| #1832 | a limpeza apaga a cópia terminada cujo rascunho de parecer é igual a um arquivo já enviado | 26/12 12:53 | sim | sim: compara com qualquer arquivo do HEAD, e nenhum conteúdo se perde |

**Algum PR sem rótulo afrouxa?** Só o #1742, já na tabela, com a ordem do dono. Os outros 16 sem rótulo não afrouxam regra protegida. Destes, aceitam ou fazem mais: #1820, #1821, #1830, #1834 e #1835, todos ditos no corpo. #1811, #1818, #1819 e #1823 não mexem em recusa.

**Com rótulo e sem afrouxar:** #1822 (texto do brief), #1829 (só recusa mais) e #1831 (abaixo).

### As sete violações da catraca contra a main
`tests/catraca.py --modo regras --base origin/main`, rodada aqui: rc 1, sete, todas `R-CONFORMIDADE`. Por isso o PR para a homolog e o da main precisam do rótulo do dono.
- `hooks/hooks.json`: o hook de parecer continua lá; só o prazo passou de 10 para 45 s (#1807).
- `hooks/_comum.py` e `hooks/parecer.py`: #1807.
- `bin/forge-check`: #1822 e #1829.
- `tests/test_forge_copia_deps.py`, três testes do #1831. Exigiam recusar a chave por causa da sobra de uma rodada morta, que era o defeito. Agora exigem que a sobra saia, que a âncora venha da conferência da própria rodada e que o link não seja seguido.

### Os 13 testes com valor esperado trocado
Todos com motivo, e a proteção segue exigida em cada um:
- #1742 (1): a falha do git segue reprovando, com a mesma mensagem.
- #1819 (1): o comando sugerido ganhou `--ignored`.
- #1822 (3): o comando do brief ganhou `--instalar`.
- #1824 (1): a cópia fica por uma conferência anterior, com outra mensagem.
- #1827 (1): o comando mostrado leva o sha no lugar do nome da ref.
- #1831 (6): a espera voltou a nascer sozinha, e a sobra não trava a chave.

### Testes e CI
- ci: a5e93b0ab244345f48caccf2b3c6822962d31315 verde
  Run 52113848133: suíte 10/10, instalação, mutação, passos e verificações longas em pass; catraca contra a develop em pass (run 52113848180).
- Os 72 pareceres que a leva traz (review, QA, segurança e devops) estão aprovados.
- Não verificado: suíte e mutação à mão (máquina carregada), a limpeza que apaga de fato, a promoção das dependências fora do sandbox, e `forge atualizar` e `forge voltar-versao` de ponta a ponta.
