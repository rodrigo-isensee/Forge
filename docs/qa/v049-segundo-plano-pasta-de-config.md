---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-pasta-de-config
commit: c000024d205152b5fbf0c0d203c055480445c7db
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 (SEGUNDO-PLANO-CONFIG-DIR, PR 1728)

Etapa E1.3913, brief v049-qa-engineer-854, head c000024d, base 8eb3ce53. Primeira rodada de QA na branch. Cópia própria do papel; depois de c000024d a branch só soma os pareceres de review e de segurança.

afrouxamento real: não. Motivo: em 180 comparações entre a base e o head, nada do que era recusado passou a ser liberado; a única mudança de decisão é recusar a entrega com shell vivo quando a pasta de configuração absoluta guarda o transcript. Nenhum teste saiu.

- ci: c000024d205152b5fbf0c0d203c055480445c7db verde

Lido nos checks do commit: suíte (10 partes), mutação das três specs do diff, instalação, teto de pulados e bateria verdes. A catraca tem rodada anterior com falha e rodada mais nova verde.

## Casos liberados e recusados de hoje
Sim, seguem iguais. Hook da base e do head em subprocesso (`python3 -s -E`), com dados de brinquedo: 16 valores da variável (ausente, vazia, `.`, relativas, `~`, absoluta, com barra no fim, inexistente, link, com `..`, raiz, longa, com quebra de linha, igual à pasta de sempre), diretório atual existente e apagado, transcript na pasta de sempre e na da variável, com shell vivo, sem shell e com shell terminado.

| Transcript | Variável | Base | Head |
|---|---|---|---|
| pasta de sempre, shell vivo | os 16 valores | recusa | recusa |
| pasta de sempre, sem shell ou terminado | os 16 valores | libera calado | libera calado |
| pasta da variável, shell vivo | absoluta válida (com ou sem barra) | libera com dúvida `caminho` | recusa |
| pasta da variável, sem shell ou terminado | absoluta válida (com ou sem barra) | libera com dúvida `caminho` | libera calado |
| pasta da variável | os outros valores | libera com dúvida `caminho` | libera com dúvida `caminho` |

Nenhum caso deu exceção solta.

## Obrigação → teste → resultado
O pedido não traz `CA-n` para esta etapa; as obrigações são as das etapas E1.3638 e E1.3891.

| Obrigação | Teste (classe PastaDeConfig) | Fronteira protegida | Resultado |
|---|---|---|---|
| Absoluta decide nas duas formas do transcript | test_absoluta_decide_nas_duas_formas, test_absoluta_entrega_normal_calada | barra no fim | passou |
| Sem a variável, vazia ou relativa, nada muda | test_sem_a_variavel_a_outra_pasta_nao_vale, test_vazia_ou_relativa_nao_vale | ausente, vazia, relativa | passou |
| Diretório atual apagado não muda a decisão | test_nao_absoluta_decide_com_o_diretorio_atual_apagado | diretório inexistente | passou |
| Link e `..` não valem | test_com_link_nao_vale | link na pasta, no pai e dentro dela | passou |
| A variável não desliga a pasta de sempre nem escolhe o arquivo lido | test_variavel_valida_nao_desliga_a_pasta_de_sempre, test_forjada_nao_troca_o_transcript_do_evento, test_forjada_nao_le_transcript_alheio | outro agente, outra sessão, outro nível | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho <base> --modulos tests.test_hook_segundo_plano`, rodado por mim no head 9d174ed84 (mesmo código de c000024d):
```
vermelho: base=8eb3ce531f99 head=9d174ed841cb módulos=test_hook_segundo_plano (restrito por --modulos)
PastaDeConfig.test_absoluta_decide_nas_duas_formas · H=ok · B=falha · prova (asserção)
PastaDeConfig.test_absoluta_entrega_normal_calada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=43; prova (asserção)=2
```
E contra o commit anterior à correção:
```
vermelho: base=ba5ac449a2c5 head=9d174ed841cb módulos=test_hook_segundo_plano (restrito por --modulos)
PastaDeConfig.test_nao_absoluta_decide_com_o_diretorio_atual_apagado · H=ok · B=falha · prova (asserção)
```
Os demais testes novos guardam o que não pode passar a valer, por isso passam na base; a prova deles é a mutação.

## Mutantes
`bin/forge-mutante --cobertura --base 8eb3ce531f9901ec6368f898427d2dd02829c8f7`: as três linhas de guarda mudadas (`hooks/segundo_plano.py:46`, `:57` e `:59`) saem cobertas. A rodada é a do CI no commit revisado: os três jobs de mutação das specs do diff verdes. A rodada local não executou (máquina acima do teto) e não foi repetida.

## Limite desta prova
Não houve sessão real do Claude Code com a variável definida; a forma do transcript é a das fixtures.
