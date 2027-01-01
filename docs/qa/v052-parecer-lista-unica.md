---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-parecer-lista-unica
commit: 193f1a91d8682851e83a6155c5fd2cbcd9165b59
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, E900.1555 (PR 2065, uma lista só do que é parecer)

- ci: 2e87e62ab2642fadb74d37e0bc8e81542d5186b0 verde

Os pendentes do head são os que esperam este parecer ou o rótulo do dono.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Modelo de ameaças fora do brief não sai como parecer de segurança | `ModeloDeAmeacasNaoEParecer.test_modelo_fora_do_brief_com_registro_nao_sai_como_parecer` | arquivo comum, com registro de autoria | passou (CI); vermelho na base |
| Modelo declarado no brief segue aceito | `test_modelo_declarado_nao_e_cobrado_como_parecer`, `test_modelo_com_registro_de_autoria_sai_pelo_brief`, `AnexoDoBriefDoPortao.test_arquivo_declarado_no_brief_do_portao_e_anexo` | declarado, com e sem registro | passou (CI) |
| Testes trocados sem perda de cobertura | `test_etapa_do_brief`, `test_catraca_dispensa_igual`, `test_parecer_lista_unica` | nome parecido, caixa, ligação, pasta com sublinhado | passou (CI); leitura do diff |

## Testes trocados
- `test_etapa_do_brief`: os dois conjuntos literais de pastas são os mesmos de antes, agora lidos do módulo de onde o `forge-check` os lê. As asserções sobre o texto do pre-push não mudaram.
- `test_catraca_dispensa_igual`: a lista derivada mantém a guarda de no mínimo 2 itens, e os valores literais seguem presos no teste acima. O arquivo de exemplo passou de `docs/qa/nova/` para `docs/security/nova/` porque a lista recusada agora é só de subpastas de segurança. Os dois testes trocados provam contra a base.

## Duas sondagens (por leitura do código e pelos testes existentes)
1. Sem escopo declarado, o modelo sai para conferência humana e não reprova. Na base também não reprovava (saía como parecer de segurança quando havia registro). A mudança do PR é só o rótulo, que passa a pedir conferência; nenhum caso que reprovava deixa de reprovar.
2. Portão que declara o modelo no `arquivos:` e o commita sem o parecer junto: a recusa na entrega de outro autor é aceitável, não é defeito. É a regra já documentada do anexo do portão (o commit traz o parecer da raiz da pasta), a mesma que já valia sem registro de autoria e que `test_anexo_mudado_sem_o_parecer_segue_fora` cobre.

## Vermelho antes do verde
Rodado pelo QA anterior desta etapa, no mesmo head e base (`forge-testes --vermelho`, 4 módulos do diff, saída 0); reaproveitado, não rerrodado.

```
vermelho: base=e7d32572851e head=2e87e62ab264 módulos=test_parecer_lista_unica,test_conferencia_dois_pedidos,test_etapa_do_brief,test_catraca_dispensa_igual (restrito por --modulos)
test_a_lista_e_a_do_forge_check · H=ok · B=falha · prova (asserção)
test_pasta_recusada_depois_do_parecer_pede_o_rotulo · H=ok · B=erro · prova (API ausente)
test_modelo_fora_do_brief_com_registro_nao_sai_como_parecer · H=ok · B=falha · prova (asserção)
test_a_lista_de_pareceres_do_forge_check_e_a_do_pre_push · H=ok · B=erro · prova (API ausente)
test_mapa_por_tipo_do_forge_check · H=ok · B=erro · prova (API ausente)
test_o_forge_check_le_a_lista_do_modulo · H=ok · B=falha · prova (asserção)
test_o_que_nao_e_parecer_segue_recusado_nos_dois · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=225; prova (API ausente)=3; prova (asserção)=4
```

## Mutação
Checks `mutação (specs do diff)` do CI no mesmo head, verdes: todos os mutantes das duas specs do pedido (`tests/mutantes/v052-parecer-lista-unica.json` e a das ameaças) morreram.

`forge-mutante --cobertura --base e7d32572851e56fab975df0e59b2355de2c3fe71`, saída 0: as linhas de guarda mudadas em `bin/forge-check` e `hooks/conformidade.py` têm mutante.

## Afrouxamento
Comparado com a base, nenhum controle ficou mais fraco. O que é aceito como parecer à frente do remoto é um subconjunto do anterior, e no hook os conjuntos de pastas são os mesmos.

## Não verificado
- Sondas próprias do QA (as duas sondagens acima e uma borda) não foram executadas: um hook recusou a execução, e a prova não foi refeita por outro meio.
- Um caso de borda anterior a este PR, visto só por leitura do código, vai no relatório para virar cartão.
- Acessibilidade e E2E: não se aplicam (sem interface).

## Revalidação no head 193f1a91 (delta desde 2e87e62ab)

- ci: 193f1a91d8682851e83a6155c5fd2cbcd9165b59 verde

Estado lido pela skill esperar-estado: checks de teste concluídos e verdes; pendentes só os que esperam o parecer ou o rótulo do dono.

### O que foi conferido
| Pergunta | Evidência | Resultado |
|---|---|---|
| O bug baixo (modo executável e busca do git que falha) está fechado e fixado em teste? | O rótulo de parecer exige também o `e_parecer`; `VereditoPorEtapa` tem os dois casos, nas seis etapas | fechado e fixado |
| A asserção mudada em `test_modelo_fora_do_brief_com_registro_nao_sai_como_parecer` só aperta? | Os dois arquivos da pasta de modelos passam a sair como fora do declarado, e nenhum rótulo de parecer de segurança aparece na saída | só aperta |
| O parecer de verdade na raiz de docs/security/, docs/reviews/ e docs/qa/ segue aceito? | Segurança: caso `v1` do `VereditoPorEtapa`. Review: `VoltaParecerSuperado`. QA: o ramo é o mesmo para todo tipo, e o `e_parecer` aceita o caminho (chamada direta, só leitura); não há teste que afirme esse rótulo para QA com registro | segue aceito |
| Remoção em arquivo com registro | `VereditoPorEtapa`, nas seis etapas | reprova, como na base |

O `_*.md` de pasta de parecer, com registro e fora do brief, passa a sair como fora do declarado (caso do `VereditoPorEtapa`).

### Testes rodados
`VereditoPorEtapa`, `ModeloDeAmeacasNaoEParecer`, `AnexoDoBriefDoPortao`, `PareceresDaBranch`, `VoltaParecerSuperado`, `test_revisor_wt.ParecerTrazido`, `test_parecer_lista_unica` e `test_forge.EntregasParalelas`: 60 testes, OK.

### Vermelho antes do verde
`forge-testes --vermelho 2e87e62ab2642fadb74d37e0bc8e81542d5186b0 --modulos test_conferencia_dois_pedidos`, saída 0. O head da rodada é o 193f1a91 mais o commit local deste parecer.

```
vermelho: base=2e87e62ab264 head=98459b201c3e módulos=test_conferencia_dois_pedidos (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-parecer-lista-unica.md, docs/qa/v052-parecer-lista-unica.md
tests.test_conferencia_dois_pedidos.ModeloDeAmeacasNaoEParecer.test_modelo_fora_do_brief_com_registro_nao_sai_como_parecer · H=ok · B=falha · prova (asserção)
tests.test_conferencia_dois_pedidos.VereditoPorEtapa.test_veredito_de_cada_caso_em_cada_etapa · H=ok · B=falha · prova (asserção)
```

### Mutação
- Local: recusada por CPU estrangulada no cgroup; nada foi executado.
- CI no mesmo head: os checks `mutação (specs do diff)` das quatro specs do diff estão verdes, entre eles `tests/mutantes/v052-parecer-lista-unica.json` e `tests/mutantes/revisor-wt-e6a-4.json`.
- `bin/forge-mutante --cobertura --base e7d32572851e56fab975df0e59b2355de2c3fe71`, saída 0: toda linha de guarda mudada tem mutante declarado.

### Afrouxamento
afrouxamento real: nenhum. Contra a base, a remoção registrada volta ao comportamento dela e os demais casos alterados só recusam mais ou pedem mais conferência. A afirmação equivalente da rodada anterior não tinha olhado a etapa de merge-integracao; o head novo restaura ali o comportamento da base.

### Não verificado
- Acessibilidade e E2E: não se aplicam (sem interface).
