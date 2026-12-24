---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-rodada-erro-interno-sem-vez
commit: 1ce318e82b7e7988944d1237d30e9b2aa1ef34db
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (erro interno no --rodada do pesado sai sem a vez, PR 1706)

Etapa E1.3722, sobre a entrega da E1.3553. Diff lido contra a base 5b9de9bec. Código de produção: só `hooks/pesado.py` (+21/-2), um comportamento, dentro do teto H1.

## Parecer
Aprovado, sem achados. O PR faz o que a etapa pede, nem mais nem menos.

O defeito existe e o PR o fecha. Rodei a classe `ErroInternoNaRodada` contra o `hooks/pesado.py` da base: 4 dos 6 testes falham, e dois clientes com o mesmo erro leem "pega". No head, os 6 passam. Os dois que já passavam são o controle sem erro e o hook comum, que não podia mudar.

### Cada cliente trata a saída 4 como sem a vez?
Sim. O `--rodada` só é chamado por `esperar_a_vez` (`bin/forge_semaforo.py:38`), que lê como "pega" apenas a saída 0 (`:43`); qualquer outra é "sem_vez". Sondei os dois clientes num projeto de brinquedo com a trava ilegível:
- `forge-mutante`: com folga na máquina, avisa e segue; com a carga acima do teto, recusa com a causa e a medida. Com o hook da base, seguia calado nos dois casos.
- `forge-testes`: segue sem a vez, como já fazia com qualquer saída diferente de 0 (`bin/forge-testes:1565`). O aviso R-TETO do hook chega ao usuário, porque o cliente não captura o stderr. Duas rodadas dele ainda podem correr juntas; o PR declara isso.

O `.githooks/pre-push` não é cliente do `--rodada`: chama o hook comum com um evento próprio (`semaforo_pesado`) e segue com qualquer saída. Para ele nada muda.

### O contrato conferido antes de pedir a vez pode parar quem hoje funciona?
Não. O `contrato_da_rodada` só roda com `--rodada`, e o hook e o módulo vêm do mesmo plugin, que hoje define as três saídas. Se uma faltasse, a saída seria 1, que o cliente lê como "sem_vez": vale a política de cada cliente, e o `forge-testes` segue.

A mudança que o usuário pode notar é outra, e é a pretendida: com um erro que persiste (por exemplo, `pesado.json` corrompido) e a máquina acima do teto, o `forge-mutante` passa a recusar. A mensagem aponta o `erros.log`.

### Há afrouxamento real?
Não. O `--rodada` só fica mais restrito, o hook comum segue liberando no erro interno (ADR 0003) e `hooks/_comum.py` não muda. Em `tests/mutantes/v048-remover-trava-pesado.json`, os ids ganharam prefixo e um trecho acompanha a linha que mudou; guardas e testes são os mesmos.

### Correção do código
- `principal_da_rodada` captura `Exception`, não `SystemExit`: as saídas próprias do `principal` (fila vencida, recusa) passam intactas.
- O `finally` de `esperar_na_fila` roda antes da captura: o erro na espera não deixa senha órfã na fila.
- O aviso que não grava fica contido, e o erro original já está no `erros.log`.
- Saídas 0 que restam sem a vez: pasta fora de projeto e sessão que acabou na fila. As duas estão declaradas no PR e não são erro interno.

### Guardas, mutantes e regras de leitura
- Cada guarda nova tem mutante em `tests/mutantes/v049-rodada-erro-interno-sem-vez.json` e teste do ramo de falha com o hook real em subprocesso e ambiente montado do zero. A mutação das duas specs do diff está verde no CI; não li o log dela. `forge-mutante --conferir` no head: todos os trechos no lugar.
- Nomes, tamanho e duplicação: `principal_da_rodada` diz o que faz, e as constantes seguem numa fonte só.
- Regras com ID: R-TETO citada pelo ID. Segurança é do parecer do `security-engineer` (`R-SEGURANCA`).
- Commits em Conventional Commits em português; fragmento em `changelog.d/` presente. O merge com a `origin/develop` atual sai limpo.

- ci: 1ce318e82b7e7988944d1237d30e9b2aa1ef34db verde
gh pr checks 1706 no head (run 51524567864): todos verdes, inclusive suíte 1-10/10, instalação e mutação das duas specs; só `bateria (espera parecer)` pendente, que espera os pareceres.
