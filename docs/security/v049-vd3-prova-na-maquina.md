---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-prova-na-maquina
commit: 3f6e503f1de9d5f3f95174c5e5f252ad3b5d9160
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, PR 1907 (E1.4284), etapa E1.4296

- ci: 3f6e503f1de9d5f3f95174c5e5f252ad3b5d9160 verde

afrouxamento real: não. O diff só acrescenta uma gravação na pasta da máquina, que nenhum controle lê ainda. Nenhum bloqueio, aviso ou prova que já existia mudou, e a falha da gravação nova não impede os antigos.

## Gatilhos
Gatilhos: controles do Forge (`hooks/doutor.py`), estado da máquina

## Parecer
Aprovado, sem achados.

**A prova só vale para a versão consultada?** Sim. A chave é a versão que o doutor acabou de consultar, e só o resultado em memória é gravado, nunca o registro do projeto (`hooks/doutor.py:131-146`). Consulta que falha, desligada, sem versão publicada ou com endereço trocado não toca no arquivo (`hooks/doutor.py:136`).

**Algo além dela é apagado?** Não, com o arquivo legível: as entradas das outras versões ficam (`hooks/doutor.py:142`), e sem mudança nada é gravado (`hooks/doutor.py:145`). Arquivo estragado não tem entrada a preservar: a próxima versão atrasada o recomeça só com a própria entrada.

**O aviso atrasa?** No máximo cerca de 0,5 s, com a trava presa (`hooks/doutor.py:48`). Na sonda, com a trava presa por outro processo, foram 0,51 s, e o aviso e a prova do projeto saíram.

| Caso | Resultado | Prova |
|---|---|---|
| S5, endereço trocado | não grava nem apaga | teste do PR |
| S9, projetos em versões diferentes | a entrada do outro fica | teste do PR e sonda |
| S10, gravação ao mesmo tempo | as duas entradas ficam | teste do PR, com dois processos |
| S11, registro do projeto alterado | não chega à máquina | teste do PR |
| S17, trava presa | desiste no prazo, registra o erro, aviso e prova do projeto saem | teste do PR e sonda com outro processo |
| Pasta em link ou aberta ao grupo | recusa, registra o erro, aviso sai | teste do PR e sonda |
| Arquivo estragado ou que não é arquivo comum | não trava, não segue link, aviso sai | sonda |

**A recusa de forma do hook deixou entrar algo?** Não. Li o diff inteiro. A palavra que o hook apontou aparece só no ambiente de teste, onde a pasta pessoal vira uma pasta temporária, o que protege a máquina real. Não há caractere invisível, mudança de permissão de arquivo, acesso à rede nem segredo. Só o hook do doutor, o teste, as duas listas de mutantes e o fragmento do changelog mudaram.

## Limite declarado
A prova da máquina só nasce quando o doutor consulta. O autor declara isso no PR. A prova do projeto já tinha o mesmo limite, então nada piora.

## Achados

## Sondas

## Detalhe dos achados
Sem achados. As sondas próprias rodaram fora do repositório, em pasta temporária e sem rede: 15 casos, todos com o resultado esperado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Executei só `tests/test_vd3_prova_maquina.py` (13 testes, OK). A suíte e a mutação são as do CI do head; os dois jobs de mutação deste PR passaram, e não li o registro deles. Não rodei varredura de segredos: a ferramenta não está no ambiente; a conferência foi por leitura do diff.
