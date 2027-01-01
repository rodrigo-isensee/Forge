---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-ameacas-nao-e-parecer
commit: d4fd43c997b758b5a5d50316bde042e1383b03c8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, modelo de ameaças declarado no brief não é parecer (E900.1499, PR 2054)

**Veredito:** aprovado, sem achado. Nenhum parecer reprovado, velho ou não conferido deixou de barrar a entrega nos casos exercitados.

afrouxamento real: não. O controle dos pareceres recusa o mesmo que na `develop`. Muda só o documento de `docs/security/ameacas/` que o brief selado declara e que nenhum portão lê como parecer: ele era recusado por engano e passa a depender do escopo declarado. O que passa a ser aceito está na tabela abaixo.

Gatilhos: controles do Forge (`bin/forge-check`, arquivo protegido).

## Achados

## Sondas

## O que foi lido
`8e2891ce57738ff8fe74b3b33b717bbfbddc68e8..d4fd43c997b758b5a5d50316bde042e1383b03c8`: `bin/forge-check:4658-4669` (a função nova) e `:4805` (o único uso), os 12 testes, a spec de mutação e o fragmento. Também as funções de que a guarda depende: selo do brief, escopo declarado, anexo do portão, reprovado escondido, leitura do frontmatter e leitura dos pareceres pelo portão.

## A entrega fica mais frouxa em algum caso?
Cada linha foi rodada num repositório de brinquedo com o `forge-check` do head e com o da `develop`, com um `parecer conferido` no Histórico e o brief declarando `docs/security/` inteira, salvo onde a linha diz outra coisa.

| Caso | `develop` | head |
|---|---|---|
| Modelo declarado no brief, sem linha `parecer:` | recusa | aceita (o objetivo do PR) |
| Texto que imita um parecer sem ser um (chave entre aspas, item de lista, negrito, citação, espaço ou quebra de linha Unicode, letra larga, marca de ordem de bytes) | recusa | aceita como modelo |
| Modelo já conferido, criado na própria branch, apagado e regravado com outro nome | recusa o nome novo | aceita o nome novo |
| Linha `parecer:` com CRLF, tabulação ou tabulação vertical | recusa | recusa |
| Reprovado tirado da raiz e regravado em `ameacas/` sem a linha, ou, já conferido, com a chave disfarçada | recusa | recusa (`parecer reprovado de seguranca escondido`) |
| Brief mudado ou alargado depois do selo | recusa | recusa (nenhum brief selado e intacto) |
| Modelo conferido, criado na própria branch, só apagado | aceita | aceita (não muda) |

- **Texto que imita um parecer:** não é caminho de ataque. O leitor do frontmatter não vê `parecer:` em nenhuma dessas formas, e o portão só lê a raiz de `docs/security/` (`documentos`, `bin/forge-check:404`): nada em `ameacas/` aprova nem reprova. O padrão da guarda é mais largo que o leitor: toda linha que o leitor aceitaria como `parecer:` é recusada.
- **Modelo conferido regravado com outro nome:** é o limite da proteção "conferido e reescrito", que vale pelo nome do arquivo. Não vira achado: a pasta só é gravada pelo papel de segurança (`hooks/conformidade.json:79`), o brief selado precisa declarar o arquivo, nenhum portão decide pelo modelo, e apagá-lo já passava na `develop`.

## Perguntas do brief
- **Caminho e caixa:** o prefixo é comparado byte a byte, com a barra final e sem normalizar. Os testes cobrem outra caixa, falta da barra, letra parecida, `ameacas/` dentro de outra pasta e `..`; todos seguem cobrados.
- **Link:** só o arquivo comum (100644) sai da cobrança. Link, executável, a própria pasta como link e o arquivo apagado seguem cobrados.
- **Linha `parecer:` disfarçada:** as duas primeiras notas acima.
- **Brief trocado depois do selo:** o hash do selo não bate e a conferência não acha brief; o escopo alargado não vale.
- **Falha do git:** a leitura que falha não isenta; só vale "leu e não achou".
- **Aceite do usuário:** a lista de pastas da guarda inclui `docs/security/aceites/`, que já não tinha tipo de parecer antes (`bin/forge-check:4803`); nada muda para ele.
- **Falso positivo:** os 9 modelos de `docs/security/ameacas/` no head são arquivo comum e nenhum tem linha `parecer:`; todos podem ser declarados.

## CI e testes
- ci: d4fd43c997b758b5a5d50316bde042e1383b03c8 verde

No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e a spec de mutação do diff terminaram verdes; faltam só os pareceres e o rótulo. Aqui rodou só a classe `ModeloDeAmeacasNaoEParecer`: 12 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais em pasta temporária, com pedido fictício. As sondas usaram a etapa `codigo`; as outras etapas foram só lidas.
