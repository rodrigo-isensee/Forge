---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p5-stacks
commit: e59b6164a4dcd4fc2e654fa37ca1ea9abfcdd411
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 BP15 P5, seção Entrega nas stacks (E14.1211, PR 1121)

- ci: e59b6164a4dcd4fc2e654fa37ca1ea9abfcdd411 verde

`gh pr checks 1121` no head e59b6164 (igual ao `gh pr view`): suíte 1 a 10 de 10, teto de pulados, instalação python 3.14, catraca e catraca (conferência), verificações longas, pareceres e passos, todos `pass`; só `bateria (espera parecer)` pendente, que espera o parecer. A suíte inteira não foi rodada aqui.

## Diff lido (contra a develop)
`stacks/node-react/pronto.md` e `stacks/python/pronto.md` (seção `## Entrega`, 4 linhas cada), `tests/test_stacks_entrega.py` (11 casos) e o fragmento do changelog. Sem código de produção.

## Desenho P5 → teste → resultado
O desenho (`bp15-entrega-de-produto`, "Stacks (P5)") pede, por stack, a seção `## Entrega` com até 5 linhas: (a) pasta do preview ou "sem preview estático"; (b) leitura de flag pela biblioteca padrão, OpenFeature opcional e só com provedor local; (c) `evento=uso` pelo logger estruturado, OpenTelemetry opcional com exportador local, nunca hospedado.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Toda stack tem a seção e as 3 linhas com os trechos | test_toda_stack_tem_entrega_com_as_tres_linhas (subTest por stack) | nova stack sem a seção | passou; vermelho na base |
| Modelo bom passa (controle do verificador) | test_modelo_bom_passa | n/a | passou |
| Sem a seção reprova | test_sem_secao_reprova | seção ausente | passou |
| Seção não se repete | test_secao_repetida_reprova | duplicada | passou |
| Teto de 5 linhas | test_acima_do_teto_reprova | 6 linhas | passou |
| Sem endereço de serviço | test_endereco_de_servico_reprova | `https://` na seção | passou |
| Uma linha por rótulo (faltando) | test_linha_faltando_reprova | 0 ocorrências | passou |
| Uma linha por rótulo (repetida) | test_linha_repetida_reprova | 2 ocorrências | passou |
| Uso nunca hospedado por padrão | test_hospedado_como_padrao_reprova | falta "nunca hospedado" | passou |
| Flag com valor padrão | test_flag_sem_valor_padrao_reprova | falta "valor padrão" | passou |
| Preview com `PREVIEW_PASTA` | test_preview_sem_a_variavel_reprova | falta a variável | passou |

Os 11 casos cobrem os 3 itens do desenho e o teto de 5 linhas, e cada ramo de `problemas()` tem o seu negativo (sem seção, repetida, teto, endereço, rótulo 0 e 2 vezes, e um negativo por trecho de `LINHAS`, menos "provedor local" e "uso", ver A1). O ramo "sem preview estático" do desenho é atendido pela stack python (`PREVIEW_PASTA` vazia, a linha cita a variável) e passa no teste.

## Cenários e resultado real
- Suíte do módulo no head: `python3 -m unittest tests.test_stacks_entrega`, 11 testes, OK.
- Vermelho antes do verde (`bin/forge-testes --vermelho e0e251db049e8a8a29c7fea97d7cad0493858953 --modulos test_stacks_entrega`): `vermelho: base=e0e251db049e head=e59b6164a4dc`; revertidos à base: changelog.d, os dois `pronto.md`; `contagem: não prova (passa na base)=10; prova (asserção)=1`. O único que lê os arquivos reais (`test_toda_stack_tem_entrega...`) prova (H=ok, B=falha). Os 10 que testam o verificador sobre texto sintético passam na base por construção: a prova deles é cada negativo reprovar o ramo, o que está exercido. Nenhum cai no head.
- Mutação: pedido de conteúdo (docs e teste), sem guarda em `bin/`, `hooks/`, `.githooks/` nem `tests/catraca.py`; não há spec de mutantes a conferir. Mutações manuais no verificador, lidas no código: teto 5 para 6 morre (o negativo de 6 linhas exige "teto 5"); teto 5 para 4 sobrevive, pois nenhum caso tem exatamente 5 linhas (A2).
- Neutralidade e `R-CUSTO`: a seção cita só ferramentas locais (pino, `logging`, `tomllib`, OpenFeature e OpenTelemetry opcionais, exportador local) e nenhum endereço; o teste de endereço protege isso.
- Declarar seguro é fora do meu domínio (`R-SEGURANCA`).

## Achados
- A1 (recomendado) tests/test_stacks_entrega.py:15 · Os trechos "provedor local" (Flag) e "uso" (Uso) não têm negativo próprio; "uso" é frágil (basta aparecer em qualquer palavra minúscula da linha) e não prende o `evento=uso` do desenho. Sugestão: exigir `"evento"` e um negativo.
- A2 (recomendado) tests/test_stacks_entrega.py:44 · Falta o caso de fronteira com exatamente 5 linhas (deve passar); baixar o teto para 4 não é detectado. Sugestão: um caso BOA com 5 linhas úteis.
