---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promover-nome-com-acento
commit: 113d408da4bf213ba2c74af4ee2f36a49eda1bf0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, etapa E900.1014 (PR 1995)

Gatilhos: controle do Forge (script da promoção)

- ci: 113d408da4bf213ba2c74af4ee2f36a49eda1bf0 verde

Resumo: o objetivo está cumprido. Nas sondas, o nome do arquivo não tira mais da conta um parecer reprovado posto direto na pasta de parecer e terminado em `.md`, em qualquer caixa. Fica uma recomendação sobre o filtro da lista, que já existia antes do PR.

afrouxamento real: não. O que parava segue parando nas sondas feitas na versão anterior e na nova. A mudança só acrescenta arquivos à conta e recusas: o nome fora do comum, a extensão em maiúsculas, o arquivo da lista que não se lê e a falha na leitura da pasta de fragmentos.

## Achados
- A1 (recomendado) scripts/promover-homolog.py:238 · O filtro da lista não cobre toda forma de mudança de um arquivo que a base já tem. Já era assim antes do PR. Correção: incluir no filtro a forma que falta, com um teste; conferida numa cópia, sem mudar os casos de controle.

## Sondas

## Detalhe dos achados
Lido: o diff inteiro, o script da promoção e a função comum que lê o git.

**A1.** Severidade baixa, esforço P, dono: o autor do PR. Depende de um arquivo de tipo incomum numa pasta de parecer; a `homolog` e a `develop` não têm nenhum hoje. O detalhe foi entregue ao dono fora deste arquivo.

**A classe percorrida**, em repositório de brinquedo, com a versão anterior e a nova:

| Família | Resultado na versão nova |
|---|---|
| Nome com acento, aspas, controle ou byte fora do UTF-8 | para e diz o arquivo |
| Extensão `.md` em qualquer caixa | para e diz o arquivo |
| Arquivo da lista sem texto na ref | para e diz o arquivo |
| Configuração da cópia sobre a forma dos nomes | não muda o resultado |
| Fragmento pendente com nome fora do comum | para e diz o arquivo |
| Subpasta, outra pasta, outra extensão e modelo com `_` | fora da conta, como antes |
| Tipo do arquivo e filtro da lista | A1 |

**Fora da conta, como antes.** O parecer do contrato fica direto numa das quatro pastas e termina em `.md`. A busca na `develop` não achou parecer reprovado fora desse lugar.

**Mensagens.** O nome com quebra de linha ou controle sai com escape, numa linha só, e não imita outra linha da saída.

**Outros arquivos.** As leituras parecidas que o autor listou ficam fora deste PR e não o seguram; o resultado das sondas foi entregue à parte.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado: o módulo de teste da etapa (7 testes, verde) e sondas locais em repositório, casa e remoto descartáveis, só no modo de ensaio; suíte e mutação são as do CI.
