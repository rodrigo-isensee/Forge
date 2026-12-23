---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-limpa-espera
commit: b26da56e388be21e9229ab0eaa64a0ef5129215d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (E1.3467, PR 1679, revalidação da volta 1)

- ci: b26da56e388be21e9229ab0eaa64a0ef5129215d verde

Aprovado. Os três achados anteriores estão corrigidos, e nenhum ataque repetido sobre o apagar novo tocou algo fora da espera.

**Afrouxamento real: não.** O delta só reduz o que é apagado: erro de sistema e falta de declaração na vigente passam a manter a espera. O que era recusado continua recusado, porque o motivo marcado como `Fica` segue sendo texto de recusa e não chega ao `promover` (`bin/forge-copia:996`).

## Gatilhos
Gatilhos: controle do Forge (classe C), remoção de arquivos por comando que roda fora do sandbox, em pasta que o agente escreve.

## Achados

## Sondas

## Detalhe dos achados
Delta lido: `dced0707..b26da56e` (`forge-check parecer delta`). Do código, só `bin/forge-copia`; o resto são duas specs de mutação e o arquivo de testes. O delta não toca hook, prova da suíte, workflow, configuração nem outro controle.

Achados anteriores:
- **A1, corrigido:** a conferência pede que o erro da subpasta suba (`bin/forge-copia:478`, `:818`), e a espera fica. Testes: `test_erro_de_sistema_na_subpasta_fica`, `test_sem_descritor_para_a_subpasta_fica`. Os outros usos do `manifesto` seguem como eram (`test_manifesto_sem_sobe_omite_a_subpasta`).
- **A2, corrigido:** o `registro.json` sai por último (`:895`), e a sobra volta a ser dita na rodada seguinte. Teste: `test_sobra_do_apagar_que_caiu_no_meio_e_dita`.
- **A3, corrigido:** as duas faltas de declaração recusam sem apagar (`:815`, `:833`, `:1000`). Teste: `test_vigente_sem_declaracao_nao_apaga`.

Ataques repetidos sobre o apagar novo (`:889`), todos fechados:
- **Links no primeiro nível e dentro de `dm`** (para pasta, para arquivo, quebrado), link duro e FIFO: a espera saiu e a pasta de fora ficou intacta.
- **Subpasta trocada por link logo antes de ser apagada:** a remoção recusou o link, a pasta de fora ficou intacta, o `registro.json` ficou, e a rodada seguinte apagou a espera.
- **Espera trocada por link antes de o apagar a abrir:** a abertura sem seguir link recusou, e nada saiu do outro lado.
- **Espera trocada depois de aberta:** só saiu o conteúdo da espera já aberta. O link e a pasta cheia postos no lugar ficaram intactos, porque o último passo só tira pasta vazia.
- **Árvore de 4000 níveis com 256 descritores:** a recusada pelo registro não saiu, manteve o `registro.json` e foi dita nas duas rodadas. A de registro bom ficou como `ilegível` nas duas. A terceira espera da rodada saiu normalmente.
- **60 esperas com erro na subpasta e 30 descritores:** todas ficaram, e a última, íntegra, foi promovida; o erro que sobe não vaza descritor.
- **`--seco`:** a fotografia da pasta ficou igual antes e depois.

O que sobra, sem ser achado: a espera funda demais fica no disco até alguém apagá-la à mão, com uma linha por rodada. É o que a P4.1 pede para erro de sistema, e quem a cria já pode ocupar o disco sem ela.

Execução: os 122 testes do arquivo mudado passaram no head. As 8 sondas rodaram em pasta temporária com HOME próprio; as trocas no meio e o erro de sistema das 60 esperas foram simulados por gancho no processo, sem corrida real. No CI do head (`gh pr checks 1679`), suíte, instalação e as quatro specs de mutação do diff estão verdes; só a `bateria` está pendente, à espera dos pareceres.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo. Ferramentas: revisão estática manual, os testes do arquivo e as sondas. Não usei varredura de segredo nem de dependência; o diff não toca workflow nem dependência.
