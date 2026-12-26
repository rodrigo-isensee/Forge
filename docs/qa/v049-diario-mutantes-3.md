---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-3
commit: 61bb91060940298e478ba910a4658c7d8d06361b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049 (PR 1719, casos de teste da conferência diária, E1.3880)

- ci: 61bb91060940298e478ba910a4658c7d8d06361b verde

Lido pela API: suíte 1 a 10, teto de pulados, instalação, catraca e baterias do `commit:` concluídos em sucesso. Os descendentes da branch até aqui só acrescentam pareceres.

## Escopo testado
Diff de 45234fbe a 61bb9106: `tests/test_ci_workflow.py`, `tests/test_catraca.py` e o fragmento do changelog. Nenhum código de produto, workflow ou spec de mutante muda.

afrouxamento real: não. Só casos de teste mudam. Os casos do reaproveitamento que saíram (contagem montada sobre 5 ou 6 jobs) deram lugar a casos a um job do limiar de 11, que cobrem as mesmas situações; o caso antigo da catraca continua, depois do caso novo.

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só job em success conta | `test_o_run_anterior_precisa_servir`, caso do teto com falha | 10 bons e 1 falho | passou |
| Job repetido conta uma vez | o mesmo, caso do job repetido | 10 distintos e 1 cópia | passou |
| Só o teto do 3.12 conta | o mesmo, caso do teto do 3.14 | 10 bons e 1 de outra versão | passou |
| Faltando um job, não reaproveita | o mesmo, casos sem a primeira parte e sem o teto | 10 de 11 | passou |
| Sem o título que declara o afrouxamento, a regra não espera o rótulo | `test_regra_sem_titulo_afrouxa_e_defeito_sai_1` | regra que só a falta da marca barra | passou |

## Os testes falham pelo motivo certo?
Sim, pela leitura da guarda, da troca da spec e dos dados do teste.

- Reaproveitamento (`tests/mutantes/v048-ci-sem-repetir-2.json`, guardas de `scripts/ci-reaproveita.py`): o teste usa 10 partes, o teto de pulados e um job alheio. Cada caso ruim tem exatamente 10 jobs válidos; afrouxar o filtro de conclusão, a deduplicação ou o padrão do teto leva a contagem a 11 e troca o resultado para `provada=true`, que o teste recusa. O caso positivo do mesmo módulo garante que o `gh` falso responde, então o `false` não vem de falha da montagem.
- Espera do rótulo (`tests/mutantes/v0481-espera-amarela.json`, guarda do título em `tests/catraca.py:2814`): a subida do limite de linhas é a regra que o título sem marca já declara e não é arquivo protegido. Por isso chega à condição; sem a exigência do título, o resultado passa de 1 para o código de espera. O teste exige 1, a mensagem do limite e nenhuma linha de espera. O segundo trecho refaz a configuração a partir da base e repete a asserção antiga.

## Dependência de relógio
Nenhuma. Os casos novos não leem a hora: os da catraca usam lista de eventos vazia e data fixa de último envio; os do reaproveitamento usam repositório descartável e respostas fixas. O prazo de 60 s por chamada do passo já existia.

## Vermelho antes do verde (R-QA)
A correção é nos próprios testes, então reverter à base não produz vermelho: os casos passam com o código de hoje, antes e depois. O vermelho desta entrega é o das trocas das specs, que não apliquei (a mutação fica no CI, pelo brief). O PR não muda spec, e o job de mutação do diff terminou em 10 s: a confirmação pela ferramenta fica para a conferência diária.

`bin/forge-testes --vermelho 45234fbe7c148a22d4f57503f0fb3c8f0f16cdab --modulos test_ci_workflow` confirma (saída 1, esperada aqui):
```
contagem: não prova (passa na base)=77
nenhum teste prova a mudança.
```

## Execução à mão
`python3 -m unittest tests.test_ci_workflow.ReaproveitaSoDeEnvioSoDeParecer tests.test_catraca.EsperaNaoEVermelho`: `Ran 61 tests in 208.289s`, `OK`. A suíte inteira não foi rerrodada.

## Janela de carga
`cpu.stat` do cgroup (sem `cpu.pressure`), início e fim da rodada dos 61 testes: `usage_usec` 467726672855 e 468564255384; `throttled_usec` 444474719221 e 445000647296. Máquina com estrangulamento alto; nada falhou.

## Cenários e resultado real
Acessibilidade e E2E de navegador não se aplicam. Sem bug aberto.
