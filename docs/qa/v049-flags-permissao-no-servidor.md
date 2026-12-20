---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-flags-permissao-no-servidor
commit: fb8a608b378e96fb919dee041e33adb721233889
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 flag de permissão avaliada no servidor (PR 1628, E1.3133)

- ci: fb8a608b378e96fb919dee041e33adb721233889 verde

`gh run list` da branch: no head fb8a608b os runs `CI`, `Catraca` e `Obsoletas` concluíram com sucesso (run 50672067901, todos os jobs verdes, só os de push na develop pulados por desenho). O mesmo vale no descendente a5bcb6e0 (diff só em docs/reviews e docs/security). Fora do que se confere: `bateria (espera parecer)`, pendente até este parecer.

## Escopo
Diff `034ce1de..fb8a608b`: uma frase no modelo `templates/projeto/docs/engineering/feature-flags.md` (tipo `permissão` passa a dizer que é avaliada no servidor e não substitui a autorização), 1 teste em `tests/test_modelo_flags.py` e o fragmento de changelog. Sem código de produção, hook, guarda ou CI; sem mutante a declarar (nenhuma linha de guarda mudada).

## Afrouxamento
Afrouxamento real: não. A mudança acrescenta uma exigência ao modelo e não remove nem enfraquece regra, invariante ou teste existente; `[afrouxa-regra]` não se aplica ao conteúdo deste PR.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Modelo diz que `permissão` é avaliada no servidor | `test_tipo_permissao_avaliada_no_servidor_sem_substituir_a_autorizacao` | frase presente na linha do tipo `permissão` | passou |
| Flag não substitui a autorização | mesmo teste (trecho `não substitui a autorização`) | idem; retirar o trecho quebra o teste | passou |
| Demais regras do modelo seguem (padrão desligado, teto, inventário, ponteiros) | 5 testes antigos de `ModeloFlags` | teto de 10 flags, 7 colunas, limite da skill | passou |
| Fragmento de changelog presente | passos do CI (changelog) | n/a | passou (CI) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 034ce1de4e5b393c4f90ab6d0a97ad2cc4b0d163 --modulos test_modelo_flags`, fim da saída:
`tests.test_modelo_flags.ModeloFlags.test_tipo_permissao_avaliada_no_servidor_sem_substituir_a_autorizacao · H=ok · B=falha · prova (asserção)`
`contagem: não prova (passa na base)=5; prova (asserção)=1`
Os 5 que passam na base são os testes já existentes, nenhum cai no head. Local no head: `Ran 6 tests ... OK`.

## Cenários e resultado real
Leitura do texto novo: a frase é uma linha única do tipo, sem quebrar a lista nem o inventário; a regex exige `avaliada no servidor` antes de `não substitui a autorização` na mesma linha `- \`permissão\``, então a remoção de qualquer metade reprova. Sem E2E, contrato de API ou acessibilidade no alcance (documento de modelo).
