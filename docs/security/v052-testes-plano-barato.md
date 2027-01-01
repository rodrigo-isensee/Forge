---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-plano-barato
commit: 99de2af23030cb8cc284773d7ee61e1ea8ebd03f
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, o corte do plano local mantém os testes baratos (E900.1589, PR 2070)

**Veredito:** aprovado, com uma recomendação não explorável. **Afrouxamento real: não:** o corte só ganha testes, o limite segue o mesmo e nenhuma regra, guarda ou asserção saiu. O mutante antigo que mudou acompanha a linha reescrita e prova a mesma guarda.

Gatilhos: nenhum

- ci: 99de2af23030cb8cc284773d7ee61e1ea8ebd03f verde

## Achados
- A1 (recomendado) bin/forge-testes:566 · não explorável: configuração de testes com aninhamento extremo derruba o plano (saída 1, sem plano), e a docstring promete que a ilegível leva a classe. Falha fechada: o envio cai na suíte inteira. Incluir `RecursionError` no `except`, como nas outras leituras do arquivo.

## Sondas

## Respostas do brief
- **A contagem guardada esconde teste?** Não. A chave é o texto inteiro do módulo (`bin/forge-testes:1101`), não o nome nem a data: texto mudado é contado de novo. Ela fica só na memória do processo, não vai a disco e não sobrevive à rodada, então não há o que plantar. O erro de leitura não é guardado. Base e head deram a mesma contagem nos 608 módulos (14.712 testes) e em 223 classes de 60 módulos sorteados.
- **O CI, a catraca e a prova da entrega mudam?** Não. A função do plano comum (`planejar`) é idêntica à da base, o CI não usa o corte, e o diff não toca `.github/`, `.githooks/` nem `tests/catraca.py`, que tem contagem própria.
- **Nome ou conteúdo hostil derruba o plano ou o esvazia?** Este PR não cria caso em que o plano saia vazio com cara de sucesso, e só o A1 o derruba, sem fingir sucesso. Em 22 sondas pelo comando, com `--listar`, contra a base, cobrindo nomes incomuns, arquivo binário, link quebrado e configuração ausente, inválida, de outro tipo ou com codificação errada, o head nunca listou menos que a base, salvo no A1. Alguns nomes incomuns, lidos direto do git, seguem sem ganhar o teste novo, como já era na base; o CI roda a suíte inteira.
- **Algum teste de guarda deixa de rodar no envio?** Não. Em 60 cortes comparados com a base, de um a 20 arquivos, nenhum módulo saiu, e só entraram o teste do índice e a classe dos invariantes. Os dois entram depois do limite (`bin/forge-testes:1176`) e não tiram vaga.

## CI e testes
No head revisado, a suíte, a instalação, a catraca e as duas specs de mutação do diff terminaram verdes; só `bateria (espera parecer)` estava pendente. Aqui rodou só `tests/test_testes_plano_barato.py`: 9 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais em repositório descartável. A comparação dos cortes parou no prazo, com 60 de 79 casos sorteados. Este parecer cobre o delta do PR, não o comportamento que já existia.
