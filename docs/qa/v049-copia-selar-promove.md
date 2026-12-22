---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: 32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-22
---
# QA: v049, `deps --selar` promove a espera conferida a modelo (PR 1658, E1.3340)

- ci: 32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff verde
<!-- gh pr checks 1658: suíte 10/10, mutação, catraca, instalação e verificações longas passaram; só `bateria (espera parecer)` pendente. -->

Aprovado, sem bloqueante. P2.4, P2.7, P2.8 e P2.9 cumpridos, com morte depois de cada um dos três passos e execuções simultâneas. Não afrouxa: a recusa de `--selar` sem `--seco` era a falta da função.

## Achados
- A1 (recomendado) bin/forge-copia:861 · `--selar --seco` diz `promoveria` quando `deps/<chave>` ou a âncora já existe, e a promoção real recusa. Reproduzido com pasta vazia no destino e com âncora existente. Nada é escrito; só o aviso engana.
- A2 (recomendado) bin/forge-copia:726 · `.package-lock.json` com `packages` vazio passa no subconjunto e a espera é promovida; a cópia nova recebeu o arquivo intruso. Lógica do P2b, sem mudança aqui. A conferência não olha conteúdo de arquivo: copiar as entradas do lockfile daria o mesmo.

## Critério → teste → resultado
Testes em `tests/test_forge_copia_deps.py`, classe `Promover`; "sonda" é roteiro meu, fora da árvore, sobre a mesma classe.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| promove e a cópia nova usa o modelo | `test_promove_e_a_copia_nova_usa_o_modelo`, `test_no_projeto_o_modelo_fica_em_forge_do_projeto` | Forge e projeto | passou |
| espera que não bate não é promovida | `test_espera_que_nao_confere_nao_e_promovida` | n/a | passou |
| P2.4 âncora da lista que bateu | `test_p2_4_mudanca_depois_da_conferencia_nao_entra_na_ancora` | mudança entre conferir e renomear | passou |
| P2.7 destino ocupado | `test_p2_7_destino_ocupado_recusa`, `test_p2_7_ancora_existente_nao_e_trocada`, `test_segunda_espera_da_chave_recusa` | pasta vazia, link, link quebrado, arquivo, âncora | passou |
| P2.8 morte depois de cada passo | `test_p2_8_morte_depois_*` (3) e sonda com duas retomadas e cópia nova | 3 passos | passou |
| P2.9 outra montagem | `test_p2_9_outra_montagem_recusa_sem_copiar` | `EXDEV` | passou |
| duas execuções ao mesmo tempo | `test_duas_execucoes_ao_mesmo_tempo_promovem_uma_vez`, `test_trava_ocupada_recusa_sem_mudar_nada` e sonda | trava | passou |
| destino ou `.novo` como link | `test_destino_que_e_link_nao_e_seguido` | link | passou |
| marca de uso | `test_marca_de_uso_antiga_e_renovada` | `.uso` antiga | passou |
| `--seco` com destino ocupado | sonda | destino, âncora | A1 |
| `packages` vazio | sonda | vazio | A2 |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_copia_deps`: 77 testes, OK.
- **Morte depois da âncora `.novo`:** a espera fica, sem modelo nem âncora final. As duas retomadas recusam (`FileExistsError` na `.novo`); a cópia nova instala a própria.
- **Morte depois do rename da espera:** modelo sem âncora final, `.novo` sobra. As retomadas não imprimem nada e não ancoram; a cópia nova instala a própria.
- **Morte depois do rename da âncora:** modelo e âncora válidos, sem `.uso`; a cópia nova usa o modelo.
- **Falha (erro do sistema) no rename da âncora:** sai `recusada`, modelo sem âncora final, nada é usado.
- **Duas execuções, com a conferência atrasada em 0,4 s para forçar a sobreposição:** 12 rodadas, metade com duas esperas da chave. Em todas: 1 promoção, códigos 0 e 2, sem traceback, âncora igual ao modelo.
- **Cópia nova entre o rename da espera e o da âncora:** instala a própria ("falta o modelo ou a âncora"); a promoção termina depois.
- Nos dois primeiros casos de morte a chave fica presa até o P4, que ainda não existe; a falha é segura. O P4 também precisa tratar o modelo sem `.uso` (terceiro caso).
- A `vista` citada na linha P2c do desenho ficou para o P4 pelo brief do corte (E1.3320); não é achado.

## Vermelho antes do verde
`bin/forge-testes --vermelho 5a6daa60932a9609f83982c5ba31208f1f7e1008 --modulos test_forge_copia_deps`, rc=0:

```
vermelho: base=5a6daa60932a head=32fb100f1fc1 módulos=test_forge_copia_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-selar-promove.md
contagem: não prova (passa na base)=62; prova (asserção)=15
```

Os 15 que provam são todos os da classe `Promover` (`H=ok · B=falha · prova (asserção)`). Os 62 que passam na base são testes já existentes. O commit `fbdef42d5` (ataques) vem antes do código.

## Mutantes
`bin/forge-mutante --processos 3 tests/mutantes/v049-copia-selar-promove.json tests/mutantes/v049-copia-selar-promove-2.json tests/mutantes/v049-copia-selar-promove-3.json`, rc=0:

```
forge-mutante: pedido=v049-copia-selar-promove rev=32fb100f1fc1
23 mutantes declarados, 23 "morreu", nenhum sobrevivente nem sem veredito
```

As specs antigas alinhadas no diff (`v049-copia-selar-seco.json`, `-6`, `-7` e `v0476-stack-deps.json`) passaram nos jobs `mutação (specs do diff)` do CI no mesmo head.

`bin/forge-mutante --cobertura --base 5a6daa60932a9609f83982c5ba31208f1f7e1008`, rc=0: toda linha de guarda mudada saiu `coberta`; quatro specs saíram `spec editada`.
