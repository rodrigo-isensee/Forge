---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-anotar-historico-sem-decisao
commit: 1b0f68bddd32f8da97d51b4d1fa45413ed903bec
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049, ANOTAR-HISTORICO-VIRA-DECISAO (PR 1716, E1.3812)

Lido o diff inteiro da branch, `37001bbc...1b0f68bd`: 5 arquivos, 212 linhas a mais, nenhuma a menos. O código de produção que muda é a recusa em `bin/forge-check:7200-7203`; o resto é o mapa de testes, a spec de mutantes, o teste e o fragmento.

afrouxamento real: não. A mudança só acrescenta uma recusa. Nenhuma recusa anterior sai nem muda, e o tipo `decisao` segue com a conferência dele. O rótulo é pedido só porque `bin/forge-check` é arquivo protegido.

Gatilhos: controles-do-forge (`bin/forge-check`, arquivo protegido pela catraca; guarda do `R-DECISAO`).

- ci: 1b0f68bddd32f8da97d51b4d1fa45413ed903bec verde

## O que foi conferido
- **Mitigação B1** de `docs/security/ameacas/v049-decisao-a-mao-recusada.md`, na parte da decisão: cumprida em `bin/forge-check:7200-7203`. A recusa avalia a linha já montada, com o marcador e a hora, e não só o texto recebido. Ela usa os próprios leitores da fábrica, sem cópia da regra: se um deles mudar, a recusa muda junto.
- **Ordem das guardas:** a recusa vem antes de qualquer escrita e sob a trava do pedido. Sai com código 2 e o arquivo fica intacto. A validação de quebra de linha, controle e caractere invisível (`recusa_do_campo`) segue antes dela.
- **Falha do módulo auxiliar:** sem ele, o leitor principal continua recusando a frase, e a anotação comum continua entrando.
- **Outros escritores do Histórico:** o selo e a entrega gravam texto fixo da ferramenta, que não abre com a frase.

## Perguntas do brief
- **Alguma forma ainda entra pelo histórico e é lida como decisão do dono?** Não achei nenhuma. Uma sonda diferencial, num pedido de mentira em pasta temporária, tentou anotar 17.472 combinações de prefixo, frase, sufixo e modelo de pedido. Cada resultado foi comparado com sete leitores (o do `forge-check`, o do brief, o do registro, o do `forge_dono`, os dois do hook `conformidade` e o do hook `meta`). Foram 4.480 recusas e 12.992 gravações: nenhuma gravada passou a contar como decisão, nenhuma recusa nova foi indevida e nenhuma recusada alterou o arquivo. A métrica de espera do dono (`bin/forge_governanca.py`) procura a frase em qualquer ponto da linha, mas é estimativa e não autoriza nada.
- **Ordem e pergunta ao dono sem a recusa, fora deste item?** Aceito. O item é a decisão, e a situação delas não piora com este PR. O cruzamento de ordens (`forge-check ordens`) é informativo, e o hook que reinjeta ordens lê um arquivo próprio, não o Histórico. A pergunta a mais aparece como aberta, que é o lado seguro. A outra parte da B1 fica no cartão ANOTAR-HISTORICO-ORDEM-E-PERGUNTA.

## Riscos aceitos e ferramentas
Nenhum achado e nenhum risco aceito. O CI do head (runs 51570025748 e 51570025686, `headSha` conferido) está verde: as 10 partes da suíte, a instalação e a mutação da spec do PR. Só faltam os checks que esperam o parecer e o rótulo. Localmente, `tests.test_anotar_historico_sem_decisao` deu 15 testes, OK. Entradas de 100 mil caracteres foram decididas em menos de 1 s. O `gitleaks` não está no PATH; o diff, lido por inteiro, não traz segredo, dependência nem workflow.
