---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-linha-em-branco
commit: feb91d03cfd0c83f3bc4b0f1fbca15ab46c75931
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2104 (E900.1721, parecer da E900.1828)

## Achados
- A1 (recomendado) tests/test_historico_sem_remover_selo.py:203 · Os casos novos usam só Edit e Write. O PR declara o MultiEdit livre na mesma exceção, mas nenhum teste o exercita: acrescente um caso que tira só linhas em branco e um que tira também a decisão.
- A2 (recomendado) changelog.d/v052-hook-linha-em-branco.md:2 · O texto diz "tirar só as linhas em branco", e o código também libera acrescentar linha em branco e trocar os espaços dela. Diga "mudar só linhas em branco", aqui e em hooks/conformidade.py:2111.

## Parecer
Aprovado. A edição que só muda linhas em branco passa, e nas sondas nada mais passou a ser aceito. É um comportamento só, dentro do teto de tamanho, e os dois achados não bloqueiam.

afrouxamento real: sim. O hook recusava a edição que mexe só nas linhas em branco antes de uma decisão, e deixa de recusar. Quem cobre é a decisão do dono de 30/12/2026 15:24, item 8, que cita este caso pelo nome. Remover, trocar ou mudar linha protegida segue recusado. O rótulo `afrouxa-regra` é necessário.

### As perguntas do brief
**1. Só linhas em branco passam?** Sim. A exceção exige as mesmas linhas não vazias, inteiras e na mesma ordem. Recuo novo, espaço no fim da linha, junção de duas linhas e troca de lugar contam como mudança e seguem recusados. Texto que o hook não lê também.

**2. Manter o `LINHA_PROTEGIDA` e criar a exceção foi o certo?** Sim, concordo com o autor. O padrão define o que é protegido e tem outro leitor, o `bin/forge_check_provas.py`; mudá-lo alteraria os dois. A exceção só é consultada depois que o hook já decidiu recusar, então o alcance dela se lê numa linha.

**3. É a forma mais simples que protege?** Sim. É uma função de uma linha, usada nos dois caminhos de escrita. Há uma forma um pouco menor no Edit, que isentaria cada leitura em separado, mas ela aceitaria edição em que uma das leituras muda texto comum. Exigir todas as leituras fica mais perto do que o dono decidiu.

**4. Write, Edit, MultiEdit e os formatos de linha?** Conferidos na sonda, com CRLF, espaço, tabulação e arquivo sem quebra no fim. Dois limites seguem como antes e estão no corpo do PR: o Edit de várias linhas que cita a decisão em arquivo CRLF, e a escrita pelo terminal. Trocar todo o arquivo de CRLF para LF também segue recusado.

**5. O custo declarado confere?** Sim, na ordem de grandeza. Num pedido falso de 1 MB, a função mudada ficou de 7% mais rápida a 2% mais lenta que a da base, dentro do ruído da máquina. Não repeti a contagem de passos do corpus, que é do autor.

**6. O teste falha na base?** Sim. Com o hook da base, o teste novo falha nos 17 casos livres, e só neles.

### Provas
- `python3 -m unittest tests.test_historico_sem_remover_selo` na cópia de revisão: 9 testes, `OK`. O mesmo arquivo de teste com o hook da base: 17 falhas, todas em `test_tirar_so_linhas_em_branco_antes_da_decisao_passa`.
- Sonda com 25 casos escritos à mão, 10 livres e 15 recusados: todos como esperado no head. A base recusa os 25.
- Base e head com as mesmas 132.608 edições geradas, em pasta vazia: 433 passam a ser aceitas, todas só com linhas em branco diferentes. Nenhuma perde linha protegida, e nenhuma que a base aceitava passou a ser recusada.
- As sondas chamam as três guardas de pedido do hook; o hook inteiro, como processo, foi exercitado pelo teste do item.
- Mutação: não rodei aqui. O check das specs do diff está verde no CI do commit revisado.
- Checks do commit revisado: concluídos e verdes, fora os que esperam o parecer ou o rótulo. Os pulados são os do push na develop e a cobertura informativa.

- ci: feb91d03cfd0c83f3bc4b0f1fbca15ab46c75931 verde
