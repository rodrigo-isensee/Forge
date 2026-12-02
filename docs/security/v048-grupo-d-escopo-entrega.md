---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-d-escopo-entrega
commit: b5d99926cc80bf3edbe66942455160867955e012
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (grupo D, corte 1, PR 1145, E14.1470, 1ª rodada)

Revisor: security-engineer, não o autor. Diff `268766ea...b5d99926`: `bin/forge-check` (`escopo_declarado`, `realinhado_do_declarado`, `mutantes_da_spec`, `spec_realinhada`, chamadas em `cmd_entrega_conferir`), `tests/test_forge_check_entrega.py`, a spec `tests/mutantes/v048-grupo-d-escopo-entrega.json` e o fragmento do changelog.

- ci: b5d99926cc80bf3edbe66942455160867955e012 verde

O `catraca` fica fora da linha `ci:`, porque espera o rótulo. Ele está vermelho no run 46968835795, que se declarou sem decisão ("há 1 rodada mais nova da catraca neste head"). O run 46968924861, o mais novo, dá `catraca (conferência)` verde e `catraca (espera rótulo)`: a mudança em `bin/forge-check` espera o rótulo do dono. Não é defeito do código.

Gatilhos: controle do Forge (conferência da entrega, `forge-check entrega`).

## Achados
- A1 (recomendado) bin/forge-check:11316 · spec_realinhada compara só (pedido, id, arquivo) dos mutantes: a spec de outro pedido com as mesmas chaves que só ganha `isentas` (ou troca `executor`) sai "spec realinhada", sem realinhar nada (sonda local). Compare também o resto da spec; só `de`, `para`, `testes` e `guarda` podem mudar.

## Detalhe dos achados
- A1. Evidência: `bin/forge-check:11312-11325`. Sonda local: a spec `outro` com `M1/bin/app` igual na base e no head e só `isentas` acrescentada no head, com `- arquivos: bin/app` no brief. Resultado: `escopo_declarado(...)("tests/mutantes/outro.json")` devolve `'tests/mutantes/outro.json (spec realinhada)'`. A docstring de `spec_realinhada` promete que "muda só o `de`, o `para` ou os testes".
  - Caminho: o autor põe uma isenta da regra dos 8 mutantes na spec de outro pedido. O `forge-mutante` soma as isentas das specs que o diff edita, e a conferência da entrega mostra o arquivo como `ok (spec realinhada)`.
  - Por que é recomendado: o ganho é só esconder a isenta. A mesma isenta cabe na spec do próprio item, o teto de 8 somadas vale para todas as specs do diff, e o diff continua lido pelos três pareceres.
  - Severidade baixa. Correção mínima: em `spec_realinhada`, exigir que as chaves fora de `mutantes` (`pedido`, `executor`, `isentas`) sejam iguais na base e no head. Em cada mutante, só `de`, `para`, `testes` e `guarda` podem mudar. Mais um caso em `test_spec_que_nao_e_so_realinhada_segue_fora` ("isenta acrescentada") e um mutante para a nova guarda.
  - Esforço P. Dono: o autor do item (`bin/forge-check`).

## Conferência do foco: arquivo protegido sem revisão
- O teste no head (`bin/forge-check:11305`) aceita só `tests/test_[^/]+\.py`, presente no head e fora de `NUNCA_PATCH_DO_DONO`. O oráculo do portão (`tests/test_oraculo_`) segue fora. Pareceres, aceites, pedidos e autoria não casam com o padrão. O teste apagado sai `None`.
- O teste de controle (`TESTE_DE_CONTROLE`, `bin/forge-check:1136`) entra no escopo, mas continua classe C. `motivo_de_controle` não lê o escopo declarado, então o parecer de segurança segue exigido. A catraca continua lendo teste que some ou afrouxa (o run 46968924861 barrou `bin/forge-check` à espera do rótulo). A isenção não tira nenhum desses portões.
- Nenhum arquivo da catraca (`PROTEGIDOS`, `SENSIVEIS`) tem a forma `tests/test_*.py`.
- A isenção nova fica depois de `if raiz is None or head is None: return None`. A chamada sem raiz e sem head (`bin/forge-check:3632`, parecer de outro pedido) continua sem ela.
- `mutantes_da_spec` falha fechada: um JSON inválido, sem `mutantes`, com tipos errados ou com o git em falha dá conjunto vazio, e o conjunto vazio não isenta. Uma spec nova (ausente na base) e a chamada sem `base` também não isentam.
- `python3 -m unittest tests.test_forge_check_entrega`: 18 testes, OK.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas usadas:
- leitura do diff;
- sonda local por chamada direta de `escopo_declarado` num repositório temporário;
- o teste do módulo;
- `gh pr checks 1145` e os logs dos dois runs da catraca.

`gitleaks`, `zizmor`, `actionlint` e Semgrep não foram usados: o diff não traz segredo, dependência nem workflow.
