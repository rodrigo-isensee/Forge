---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-ancora-orfa
commit: fee165d2c56a998e778a0ca89f0b285bf0f7f4e1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-copia-ancora-orfa (E1.3725, PR 1707)

## Para o dono: o teste apagado
**afrouxamento real: não**

`Promover.test_p2_7_ancora_existente_nao_e_trocada` exigia recusar a espera quando há âncora sem modelo. A classe `AncoraOrfa` não repete essa exigência: ela a inverte, porque é isso que a etapa pede (P2.7 e P4.5 do desenho mandam apagar a âncora órfã e seguir). O corpo do teste antigo, rodado neste head, falha com `promovida ...; apagou a âncora órfã da chave`.

O que segue valendo do teste antigo, e onde está provado:

| Proteção | Prova no head |
|---|---|
| Com o modelo no lugar, a âncora não é trocada | `test_modelo_presente_nao_perde_a_ancora` (pasta, pasta vazia, link, link quebrado, arquivo) |
| O `promover` recusa quando a âncora existe | `test_modelo_que_some_depois_da_olhada_nao_troca_a_ancora`, com o mutante do segundo operando de `ocupada` |
| Espera que a conferência recusa não mexe na âncora | `test_espera_recusada_pela_conferencia_nao_apaga_a_ancora` |

**O que o dono precisa saber antes de pôr o rótulo.** A âncora sozinha deixa de fixar o conteúdo de uma chave já selada. Reproduzi: com o modelo promovido, apaguei `deps/<chave>`, pus uma espera da mesma chave com um arquivo a mais e o manifesto refeito, e o `deps --selar` a promoveu; o arquivo chegou à cópia nova. Antes, a chave ficava recusada. Não conto como afrouxamento porque a decisão D2 (2026-12-14 13:13) já aceita, na primeira promoção, espera e manifesto alterados de forma coerente, e a conferência é a mesma. O novo é o risco valer também para chave já selada, e o corpo do PR não diz isso (A1). Com o modelo no lugar, a mesma troca é recusada.

## Achados
- A1 (recomendado) bin/forge-copia:1045 · o corpo do PR não diz que a promoção passa a valer para chave já selada: reproduzido, modelo apagado e espera da mesma chave com arquivo a mais e manifesto refeito promove, e o arquivo chega à cópia nova. Dizer no corpo antes de o dono decidir o rótulo.

## Conferência
- **Pedido:** a âncora sai só depois da conferência da espera, só sem nada em `deps/<chave>`, pelo fd e sem seguir link; a espera promove na mesma rodada. Nada além disso.
- **Corrida:** outra rodada não entra no meio, porque a execução segura a trava da limpeza. O agente que põe ou tira `deps/<chave>` entre a olhada e a promoção só consegue uma recusa ou um modelo sem âncora, que ninguém usa.
- **Prévia igual à execução:** a âncora que é pasta é recusada nos dois modos. A falha por permissão o `--seco` não prevê, e o PR diz isso.
- **Captura de erro nova:** o diff não cria nenhuma cláusula `except`. `apagar_orfa` deixa o `OSError` subir para a captura que já existia em `selar_esperas`. Os dois erros têm teste (`test_ancora_que_nao_sai_nao_promove`; a pasta no `--seco`, em `test_seco_preve_o_que_ja_existe`), e há mutante para o `unlink` engolido e para a recusa da pasta.
- **Casos "só âncora" que saíram de `LimpaEspera` e `EsperaVencida`:** a espera que fica por erro de sistema e vence em 7 dias segue provada com o lockfile ausente.
- **Mutantes:** `forge-mutante --cobertura` dá as cinco condições mudadas como cobertas, e `--conferir` acha todos os trechos no lugar. As oito specs do diff estão verdes no CI.
- **Testes à mão:** `AncoraOrfa` e `Promover`, 34 testes, OK.
- **Tamanho:** `bin/forge-copia` +24 −7, um comportamento.

## Não verificado
- A rodada real do `deps --selar` fora do sandbox: os testes e as sondas usam pasta temporária.
- Um mutante meu, a prévia voltando a chamar `ocupada`, não rodou: a máquina estava acima do teto de carga. Pela leitura, `test_seco_diz_e_nao_apaga` o mata.

## Parecer
**Aprovado.** Nenhum bloqueante; um recomendado, só no texto do PR.

`gh pr checks 1707` no head: verde, fora `catraca` e `catraca (conferência)`. Li o log: a única falha é o teste apagado, que pede o rótulo do dono. `bateria (espera parecer)` espera os pareceres. O merge continua preso ao rótulo.

- ci: fee165d2c56a998e778a0ca89f0b285bf0f7f4e1 verde
