---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-destino-conferido
commit: 7c33ca9674c7547a24f790ca788a714609c5e988
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, volta de versão com destino conferido (E900.484, PR 1815)

**Veredito:** aprovado, sem achado novo. **Afrouxamento real: não:** a volta recusa mais casos do que antes, e nenhuma guarda ou asserção de teste saiu. As specs de mutação alteradas acompanham as linhas que mudaram e provam as mesmas guardas.

Delta lido: 27e0b85230d3260f0a1bfd3cd52d906eda9c36e6..7c33ca9674c7547a24f790ca788a714609c5e988. O item é reservado: o detalhe fica fora deste parecer.

Gatilhos: nenhum da lista da R-SEGURANCA.

- ci: 7c33ca9674c7547a24f790ca788a714609c5e988 verde

## Achados

## Sondas

## Achados anteriores
- **A1, fechado:** a conferência recusa também o destino que é pasta (`bin/forge-voltar-versao:89-90`), e a cópia grava só no caminho conferido (`bin/forge-voltar-versao:105`). A sonda que reprovou o head anterior agora sai com recusa e nada gravado fora. Há teste e mutante para as duas partes.
- **A2, fechado:** na recusa depois de criada a branch da volta, ela é solta e apagada, e a pessoa retorna à branch ou ao commit em que estava (`bin/forge-voltar-versao:148-150`). Há teste com a `develop` aberta em outra cópia e com o commit solto.

## O que foi conferido
- **Destino fora da `.forge/`:** nas variações de destino que sondei, a volta recusou antes de trocar o plugin, sem mudar arquivo fora da pasta.
- **Voltas comuns:** seguem saindo 0 a volta simples, a partir de outra branch, com o commit solto, com pasta apagada pela atualização, com arquivo que virou pasta comum e com atalho interno para arquivo. O ponto de retorno não guarda atalho para pasta (`bin/forge_versoes.py:942`), então ele não causa recusa sozinho.
- **Mensagens:** a recusa depois da troca do plugin não manda mais rodar de novo (`bin/forge-voltar-versao:151`), e os nomes que ela lista saem escapados (`bin/forge-voltar-versao:95`).

## CI e testes
No head revisado, as 10 partes da suíte, a instalação de ponta a ponta, a catraca e as quatro specs de mutação do diff terminaram verdes; só `bateria (espera parecer)` estava pendente. Aqui rodaram `tests/test_voltar_versao_destino.py` (13 testes, verdes) e as sondas próprias, em repositório de brinquedo.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; as varreduras de segredo e de análise estática não estão instaladas aqui. Este parecer cobre só o delta; as baixas já registradas na etapa anterior seguem fora dele e não bloqueiam.
