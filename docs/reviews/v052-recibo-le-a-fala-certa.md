---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-recibo-le-a-fala-certa
commit: 599446a7ed5078fd95d4e4a68fbcec03f54fc331
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, o hook do recibo lê a fala certa (PR 2017, E900.1172)

- ci: 599446a7ed5078fd95d4e4a68fbcec03f54fc331 verde

## Parecer
**Aprovado, sem achados.** O texto de uma mensagem que também aciona ferramenta deixa de ser lido como fala final, e o recibo dado antes do agente deixa de se perder.

afrouxamento real: não. A regra segue a mesma: agente acionado sem recibo antes, no turno, é recusado. O que passou a ser aceito traz o recibo antes do agente, numa mensagem que ainda acionava ferramenta e por isso não encerrava o turno. Nenhum teste, asserção ou mutante saiu; o M28 da v048 só acompanha a linha que mudou.

### O recibo continua exigido onde era?
Sim, nos casos sem recibo antes do agente. Rodei o hook da base e o do head com os mesmos transcritos de mentira, com aviso de tarefa (`volta` é a recusa por falta de recibo):

| Transcrito | Base | Head |
|---|---|---|
| recibo, aviso e agente na mesma mensagem | volta | passa |
| texto sem a linha do contador, aviso e agente na mesma mensagem | volta | volta |
| agente e depois o recibo na mesma mensagem, aviso no fim | passa | volta |
| fala final numa mensagem, aviso, agente em outra | volta | volta |
| recibo e Bash numa mensagem, fala final em outra, aviso, agente numa terceira | volta | volta |
| recibo, aviso e Bash na mesma mensagem, resultado, agente em outra | volta | passa |
| Bash e texto com a linha na mesma mensagem, sem resultado, aviso, agente em outra | volta | passa |

As duas últimas linhas vão além do caso descrito no PR: o agente está em outra mensagem. Seguem a mesma leitura, porque a mensagem com ferramenta não é fala final e o recibo veio antes do agente. A última não traz o resultado do Bash; não há registro de que o cliente grave assim.

### A causa é real no formato dos testes que já existem?
Em parte. As quatro formas de aviso vêm de `tests/test_hook_recibo.py`, e o defeito se reproduz com elas na base. Os transcritos desse arquivo não têm `message.id`; é o teste novo que o acrescenta. O id repetido entre registros já é conhecido no repositório: `docs/transcricoes.md` e `bin/forge-ritmo` contam uma vez os registros com o mesmo `message.id`. Que o aviso caia entre os dois registros no uso real não está provado, e o PR o diz.

### O que continua
Transcrito que não guarda o texto do recibo segue recusado. O PR e `docs/hooks.md` declaram esse limite, e o cartão não fecha com esta entrega. Não bloqueia.

### Código, testes e CI
- Registro sem id, ou com id que não é texto, segue lido como antes. O acesso a `message` em `id_da_mensagem` só ocorre depois de `blocos` achar conteúdo, então não há erro novo em registro malformado.
- `tests.test_recibo_le_a_fala_certa`: 7 testes, OK, rodados no head.
- CI do head: concluído e verde, com as 10 partes da suíte, a instalação, a catraca e a mutação das duas specs do diff. Só resta pendente `bateria (espera parecer)`. A mutação não foi rodada à mão.
