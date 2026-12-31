---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-contribuicao-env-renomeado
commit: ed5113b48015894ac6b9403b8eab8cae0d9760f1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: conferência da contribuição e arquivo de segredo (E900.1044, PR 1997)

A lista de nomes da conferência passa a recusar o arquivo de segredo renomeado, copiado, de tipo trocado, com outra caixa ou em pasta com sinais no nome. Não achei regressão, e não há achado.

- ci: ed5113b48015894ac6b9403b8eab8cae0d9760f1 verde

afrouxamento real: não. O filtro novo contém o antigo: entra todo estado, menos o apagado, que já ficava de fora. A comparação de nome aceita mais formas. O único nome que passa e antes era recusado é o modelo permitido em pasta com sinais no nome, uma recusa por engano, e as linhas somadas dele seguem lidas. Nenhum teste existente mudou.

## Gatilhos
Gatilhos: segredos e configuração

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido, com o script da base (6435b099) e o do head lado a lado, em repositórios descartáveis:

- **Estado** (`scripts/verificar-contribuicao.sh:38`): novo, mudado, só de modo, link e renomeado sem mudança são recusados; o apagado passa. O renomeado sem mudança passava na base. Copiado e tipo trocado: `tests/test_contribuicao_env_renomeado.py`.
- **Nome e caixa** (`scripts/verificar-contribuicao.sh:34-36`): caixa mista, sufixo e byte fora do UTF-8 na pasta ou no sufixo são recusados, em localidade UTF-8 e em C. Os três modelos passam; o modelo com sufixo a mais é recusado.
- **Saída** (`scripts/verificar-contribuicao.sh:36`): quebra de linha, tabulação e escape do nome saem como `?`; o nome não abre linha própria no log.
- **Submódulo:** com esse nome, é recusado na configuração padrão, igual à base.
- **Configuração do git da cópia:** detecção de renomeado desligada, com cópias ou com limite baixo, prefixos do diff, cor, comando externo e citação de nome não escondem o arquivo no head. Arquivo de ordem ilegível faz o script sair com erro, sem aprovar.
- **Linhas somadas** (`scripts/verificar-contribuicao.sh:41-57`, sem mudança no PR): com mawk, o segredo é achado em arquivo de nome fora do UTF-8, com aspas, tabulação, quebra de linha ou espaço, e em linha com bytes fora do UTF-8, nas duas localidades.

Teste novo do PR: 9 de 9 aqui. A suíte e a mutação são as do CI do head.

Os limites que já existiam na base e que este PR não cria nem aumenta foram relatados à coordenação, fora deste parecer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git, mawk e o interpretador de comandos do sistema.

Sem prova: o gawk não existe neste ambiente. A leitura das linhas somadas com nome fora do UTF-8 e segredo não foi executada com ele, e o teste do PR não traz esse caso; esse trecho é igual ao da base.
