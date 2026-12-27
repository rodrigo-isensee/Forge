---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.8
branch: melhoria/release-0.50.8
commit: 60e9574f87da562cc9ce6bbffd1feefb722b6901
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: leva da 0.50.8 contra a main (release-0.50.8 E2.4, PR 1814)

Aprovado, sem bloqueante. No saldo, a leva aperta as leituras e as recusas. Uma recomendação não explorável, que só aparece com dois PRs vistos juntos.

Lido: `origin/main..60e9574f`, com a main em b189aec35 e a develop em 6d5ad1f58: 21 PRs e a marca. Fora de documentos e testes, o diff foi lido inteiro; nos testes, as linhas retiradas.

## Gatilhos
Gatilhos: nenhum da lista da R-SEGURANCA no diff contra a main; parecer pedido pela promoção.

- ci: 60e9574f87da562cc9ce6bbffd1feefb722b6901 verde

## Achados
- A1 (recomendado) bin/forge-voltar-versao:137 · não explorável: a lista dos arquivos fora do registro (#1784) imprime o nome cru, e a dos mantidos (#1810), na mesma volta, o escapa. Reproduzido: um nome com controle de terminal sai cru numa e como código na outra. Correção: passar `n` por `mostrar`.

## Sondas

## Detalhe dos achados
**A1.** Severidade informativa, esforço P, dono: o autor da volta de versão (`tech-lead`).

- **Evidência:** repositório de brinquedo com dois arquivos de `.forge/` marcados para o git não acompanhar, os dois com controle de cor no nome, um deles mudado. O mudado saiu escapado (`bin/forge-voltar-versao:129`); o outro saiu cru. O arquivo mudado ficou intacto e nenhum dos dois entrou no registro.
- **Por que não é explorável:** quem põe esse nome no projeto já grava em `.forge/` e nos ganchos, que rodam na máquina da pessoa. Ela ainda precisa ter marcado o arquivo. O ganho é só sujar o texto do terminal.
- **Junto na correção:** a lista dos arquivos que a atualização criou (`bin/forge-voltar-versao:161`) também sai crua, como já saía na main.

## As perguntas do brief
**As notas descrevem furo aberto?** Não. Li as 23 entradas da seção 0.50.8 e o corpo do PR. O corpo cita como pendência a pasta do manifesto que é atalho quebrado, no vigia do CI. É limite conhecido, sem caminho de ataque: pede escrita na cópia da própria pessoa, e o vigia só informa; quem barra o merge são os checks exigidos no GitHub.

**Os PRs juntos abrem algo que nenhum abre sozinho?** Só o A1. Por grupo:

- **Volta de versão (#1784, #1808, #1810):** as três guardas se somam. A conferência antes da confirmação não roda o filtro do projeto; a cópia pula o arquivo escondido com mudança; o registro só leva o que o commit de antes tinha. Depois da confirmação, a troca de branch, a comparação e o registro usam o git comum, com o filtro, como na main.
- **Atualização (#1779, #1787, #1806):** o aviso de submódulo que passou a aparecer já chega com os caracteres de controle trocados (`bin/forge-upgrade:61`), e só a linha dele é repassada.
- **Vigia e espera do CI (#1780, #1782, #1790, #1792, #1813):** toda dúvida nova sai com erro 2. O 3 do laço segue querendo dizer que falta parecer ou rótulo, não aprovação.
- **Prazo da suíte (#1781, #1804):** com os dois juntos, a parte presa na descoberta e sem leitura dos processos ainda termina vermelha, porque a saída 1 está no `finally`.
- **Pareceres (#1783, #1786):** parar no commit não dispensa publicação, conferência nem parecer exigido.
- **`forge-testes` e `forge-mutante` (#1788, #1812):** prazo estourado segue sem veredito verde, e a data própria por escrita evita aprovar com compilado velho.
- **Demais (#1785, #1789, #1791, #1809):** o projeto só escolhe qual comando de instalar aparece, e o texto vem do Forge. Os comandos sugeridos pela limpeza deixam de rodar programa da config da cópia.

## Afrouxamento
afrouxamento real: não

Regras afrouxadas na versão: nenhuma. Os pontos que passam a aceitar ou a mostrar menos, e por que não contam:

| PR | O que muda contra a main | Afrouxa? |
|---|---|---|
| 1808 | a volta aceita o arquivo com filtro igual ao objeto guardado e o filtro configurado depois do commit | não: sem perda e fora do registro, medido no parecer do PR; em troca, recusa dois casos que passavam |
| 1784 | a volta conclui com o checkout esparso | não: o registro ficou mais restrito |
| 1790 | o laço para de esperar quando só falta parecer ou rótulo | não: o 3 não é aprovação |
| 1791 | o status sugerido não mostra mudança só dentro de submódulo | não: a cópia continua retida |
| 1783 | o revisor para no commit | não: o envio segue conferido |

- **Catraca contra a main, rodada aqui:** rc=0. Só lista 18 testes com valor esperado trocado, os mesmos do corpo. Li as trocas: nos 18, a recusa ou a retenção continua exigida.
- **Rótulo:** a leva não pede `afrouxa-regra`. A tabela do corpo confere com o diff.

## A marca
Contra a develop, muda só a versão nas duas `plugin.json`, o `CHANGELOG.md`, os 21 fragmentos apagados e `tests/mutantes/release-0.50.8.json`, que é dado de teste. Nenhum código novo.

## Limites
- A suíte e a mutação completas não rodaram aqui; vale o CI, que tem a develop como base. A rodada com a base main só se conhece no PR para a main.
- `forge atualizar` e `forge voltar-versao` da 0.50.7 para a 0.50.8 não foram ensaiados de ponta a ponta.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

- **CI de 60e9574f:** runs 51940592178 e 51940592132: suíte 10 de 10, instalação, mutação da spec do diff e catraca verdes; falta só a etapa que espera os pareceres.
- **Rodado aqui:** 29 testes da volta (`tests/test_voltar_versao_escondido.py` e `tests/test_voltar_versao_esparso.py`), OK; a sonda do A1; a catraca contra a main; `scripts/verificar-contribuicao.sh`, sem segredo no diff contra a develop.
- **Lacuna:** varredor de segredos e analisadores de workflow não estão no PATH.
