---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-pronto-aviso-curinga
commit: 11b283f808e788365edde4fe4b117de1309b0466
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, aviso do curinga no pronto rápido (E900.1617, PR 2077)

**Veredito:** aprovado, com uma recomendação não explorável, a mesma do review e do QA.

**afrouxamento real: não.** O diff muda só texto em três arquivos. Os comandos entregues pelas duas stacks são os da base, e nada muda em hooks, testes, CI, modelos, regras nem ferramentas.

Gatilhos: nenhum

- ci: 11b283f808e788365edde4fe4b117de1309b0466 verde

## Achados
- A1 (recomendado) changelog.d/v052-pronto-aviso-curinga.md:2 · não explorável: "em outra linha" não diz qual, e a conferência do comando próprio depende da posição. Dizer "logo depois da linha `rapido`", aqui e no `pronto.md` das duas stacks.

## Sondas

## Respostas do brief
- **O texto promete demais?** Não, salvo o lugar da linha (A1). O risco do curinga é real: um laço que pula arquivo inexistente achou o script defeituoso sem o `set -ef` e saiu com sucesso com ele; sem esse pulo, deu erro. O "pode" do texto está certo. A frase nova sobre o nome entre aspas promete menos que a anterior.
- **O texto ensina a escapar?** Não. Ele descreve um erro de configuração e a forma certa, para quem mantém o próprio hook. Quem edita esse arquivo já controla a checagem local, e o texto não dá acesso novo a ninguém.
- **Algum controle fica mais fraco?** Não. A frase retirada era uma afirmação da documentação; o comando que ela descrevia não mudou.
- **Repositório público:** termos neutros, sem segredo, dado pessoal nem nome de projeto no diff.

## Detalhe dos achados
**A1**, informativa, esforço P, dono: o autor do PR. No hook montado a partir do modelo, o comando próprio posto logo depois da linha `rapido` reprovou o script defeituoso e aceitou o certo, com e sem arquivo de detecção na raiz. Não há caminho de ataque: a checagem é local e é de quem a edita.

## CI e testes
No head revisado, a suíte, a instalação, a mutação e a catraca terminaram verdes; pendentes só os status que esperam este parecer. Aqui rodaram só os dois módulos de teste do comando do pronto rápido: 9 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Leitura do diff e sondas locais em pasta descartável. `gitleaks` não está no ambiente: a busca por segredo foi a leitura das 8 linhas novas. As ferramentas reais das stacks não rodaram, e o caso do nome entre aspas não foi medido aqui.
