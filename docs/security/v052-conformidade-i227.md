---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-conformidade-i227
commit: 7e4c0b4d066a2885120e48b4a5975a839e2f4b36
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, I-227 no hook `conformidade` (E900.1690, PR 2085)

Gatilhos: controle do Forge (hook `conformidade`), analisador de entrada, regra afrouxada por decisão do dono.

Vale o veredito da rodada 2, no fim do arquivo: **aprovado**.

## Rodada 1 (head d321aca02)
**Veredito da rodada:** reprovado, por um achado bloqueante de severidade baixa e correção pequena. O CI daquele head estava verde.

**Afrouxamento na rodada 1:** o previsto na decisão do dono de 30/12 15:24 (gravar em outro pedido pela ferramenta) e um a mais, fora dela (A1). Nenhum teste saiu nem deixou de rodar: o diff só acrescenta testes, casos e mutantes.

## Achados anteriores
- A1 (bloqueante) hooks/conformidade.py:1880 · a condição da exceção é mais larga que o caso decidido pelo dono: uma forma que a base recusa passa a ser aceita; reproduzido em projeto descartável. Corrigir com teste e mutante. Detalhe no relatório da etapa.

## Detalhe da rodada 1
**A1.** Severidade baixa: a gravação continua a ser a da ferramenta, que só acrescenta, e no ensaio a linha protegida ficou intacta. Bloqueia por ser defeito provado num controle, contra o que o PR promete. Esforço P. Dono: tech-lead.

Conferido naquele head:
- **O próprio pedido de exemplo:** por link simbólico ou físico, caminho, maiúscula, raiz trocada, redireção e opção repetida, segue recusado (`tests/test_conformidade_i227.py`).
- **O outro pedido também com linha protegida:** a resposta é a mesma da base sem o pedido de exemplo (livre, no `anotar` e no `entrega`), por sonda nas duas versões.
- **Política do papel:** a conferência do caminho continua a valer, porque só a das linhas do exemplo é dispensada.
- **Busca do arquivo:** as raízes do hook são as mesmas da ferramenta, e basta uma duvidosa para recusar.

## Rodada 2 (head 7e4c0b4d0)
**Veredito:** aprovado. O A1 está fechado e o conserto não trouxe defeito novo.

- ci: 7e4c0b4d066a2885120e48b4a5975a839e2f4b36 verde

**afrouxamento real: sim**, só o que o dono decidiu em 30/12 15:24: o `anotar` e o `entrega --pedido` de outro pedido deixam de parar na linha protegida do pedido de exemplo. O afrouxamento a mais da rodada 1 saiu.

**Delta lido** (`forge-check parecer delta`, de d321aca02 a 7e4c0b4d0): um commit. No domínio, `hooks/conformidade.py` (a condição nova) e `tests/test_conformidade_i227.py` (um teste a mais). Fora dele, o fragmento do changelog e as duas specs de mutação. Nenhum teste saiu; um mutante passou a apontar outro teste.

## Detalhe dos achados
**A1 fechado.** A exceção agora exige que a primeira palavra da linha seja o `forge-check`, pelo nome ou pelo caminho, e a segunda, o subcomando (`hooks/conformidade.py:1881-1885`). Provas:
- as formas da rodada 1 que a develop recusa voltaram a ser recusadas, por sonda nas duas versões em projeto descartável;
- teste `test_so_o_forge_check_prova_o_destino`, que troca só o programa da linha;
- mutante que retira a condição, na segunda spec; a mutação do CI está verde neste head.

**Programa de mesmo nome em outro caminho.** A linha de outro pedido fica livre; a develop a recusa quando existe o pedido de exemplo protegido. Não é achado: o nome não dá capacidade nova em relação à develop, e exigir um caminho fixo quebraria o `bin/forge-check`, caso legítimo com teste. Com o próprio pedido de exemplo como destino, a linha desse programa segue recusada.

**Outras formas em torno da condição:** atribuição, `PATH` trocado e interpretador antes do programa têm a mesma resposta da develop. O pedido posicional ao lado do `--pedido` passa pelo hook, mas a própria ferramenta não o aceita (lido no código dela).

## CI e testes
No head revisado, a suíte (10 partes), a instalação, a conferência da catraca e as duas specs de mutação terminaram verdes; só `bateria (espera parecer)` e `catraca (espera rótulo)` estão pendentes. Aqui rodou só `tests/test_conformidade_i227.py`: 17 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do código e sondas locais em projetos descartáveis, com o hook chamado como processo; não rodei varredura de segredo nem análise estática.
