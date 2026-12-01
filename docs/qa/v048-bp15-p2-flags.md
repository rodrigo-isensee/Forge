---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p2-flags
commit: 9544fac208e85087201c60f85e36a7e1ac9c4218
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 BP15 P2, inventário de feature flags no modelo de projeto (E14.1121, PR 1110)

- ci: 9544fac208e85087201c60f85e36a7e1ac9c4218 verde

## Critério → teste → resultado
Sem especificação de UX; as obrigações são as do diff (E14.1098): inventário de 7 colunas, regra (padrão desligada, valor padrão na falha, teto 10, cartão de remoção), linha de leitura em `praticas.md`, item 13 na skill dentro do limite, núcleo neutro de biblioteca (ADR 0001).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Inventário com as 7 colunas na ordem | `test_inventario_tem_as_sete_colunas` | cabeçalho exato | passou |
| Padrão desligada, valor padrão na falha, teto 10, cartão de remoção | `test_regra_padrao_desligada_valor_padrao_na_falha_e_teto` | teto 10 | passou |
| Linha "Flag com dono" única em `praticas.md`, de leitura | `test_praticas_tem_a_linha_de_leitura_apontando_para_o_modelo` | exatamente 1 linha | passou |
| Skill aponta o modelo e cabe em `limite_linhas.skill` (73 de 133) | `test_skill_aponta_para_o_modelo_dentro_do_limite` | limite de linhas | passou |
| Núcleo sem biblioteca de flag | `test_nucleo_nao_cita_biblioteca_de_flag` | 12 nomes x 3 arquivos | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho origin/develop --modulos test_modelo_flags`:
```
vermelho: base=37048f5afe61 head=9544fac208e8 módulos=test_modelo_flags (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v048-bp15-p2-flags.md, skills/engineering-practices/SKILL.md, templates/projeto/docs/engineering/feature-flags.md, templates/projeto/docs/engineering/praticas.md
mantidos no HEAD: tests/test_modelo_flags.py
contagem: prova (API ausente)=3; prova (asserção)=2
```
Os 5 testes caem na base e passam no head.

## Orçamento de texto e testes afetados (local)
`python3 -m unittest tests.test_modelo_flags tests.test_orcamento_instrucao tests.test_clareza tests.test_metricas_texto`: 27 testes, OK. A skill ficou com 73 linhas e a edição trocou texto por texto (removeu duas frases do checklist para abrir o item 13), sem perder regra com ID. `bin/forge-testes` inclui `test_modelo_flags` em CONTEUDO, que é o grupo certo (lê skills/ e templates/).

## Mutação
Diff sem regra de código nova (só texto de modelo e uma tupla de classificação de testes); sem mutante declarável. Obrigação sem guarda em teste: a menção de "data de remoção" e "vencida é achado recomendado" no modelo não tem asserção própria (a linha de leitura em `praticas.md` e o item 13 da skill têm). Risco baixo, não bloqueia.

## Não verificado
`forge-check proximo --etapa E14.1121` recusou a etapa de 4 dígitos (defeito conhecido); a suíte inteira não foi rerrodada, vale o CI do head.
