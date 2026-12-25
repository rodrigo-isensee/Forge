---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-verde-so-com-pass
commit: 40321b9c9408c14e1cbef9553749b70ade586d3c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052 E900.159, o laço do PR só diz verde com ao menos um `pass` (PR 1755)

Aprovado. Afrouxamento real: não. Comparado com a develop, nenhuma lista de checks passa a sair 0 ou 3 onde antes saía 1 ou esperava: o verde pede um `pass` e o conjunto do que conta como falha só cresceu.

- ci: 40321b9c9408c14e1cbef9553749b70ade586d3c verde

Lido nos check-runs do próprio head: suíte nas 10 partes, `teto de pulados`, `verificações longas`, `instalação`, `catraca` e os dois jobs de `mutação (specs do diff)` com `success`. Os `skipped` são os jobs de push na develop e a cobertura informativa. Suíte e mutação não foram repetidas aqui.

## Achados
- A1 (recomendado) skills/esperar-estado/SKILL.md:22 · nenhum teste nem mutante cobre o `NF>1&&`: sem ele, um aviso do gh sem tabulação junto de lista verde sai checks:1. Vale também para envio-longo.md:64. Falta um caso com linha solta e `pass`.

## Plano: obrigações
Do cartão ESPERAR-ESTADO-ESPERA e das quatro perguntas do brief. Acessibilidade e permissões: n/a (texto de skill, sem tela).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: verde pede ao menos um `pass` (lista vazia ou só `skipping`) | `test_so_check_pulado_nao_da_verde`; sonda CT-1 | vazio, só pulados | passou |
| CA-2: `pass` com `skipping` segue verde | `test_check_pulado_junto_de_pass_segue_verde`, `test_tudo_terminado_encerra_com_o_resultado` | um `pass` | passou |
| CA-3: check pendente segura o laço | `test_check_pendente_de_verdade_segura_o_laco_mesmo_com_falha`, `test_so_a_espera_na_lista_ainda_e_pendente` | pendente com falha | passou |
| CA-4: resultado desconhecido é falha nos dois laços | `test_resultado_desconhecido_nunca_da_verde`, `test_check_cancelado_sai_como_reprovado`; sonda CT-2 | trecho de `pass`, coluna vazia | passou |
| CA-5: a tabela de saídas descreve os laços | `test_a_skill_diz_o_que_o_checks_1_cobre`; leitura da tabela contra o `awk` | n/a | passou |

## Cenários e resultado real
Os testes de `LacoDoPr` rodam o laço com teto e o sem teto pelo mesmo `conferir`.

Sonda de brinquedo: só o programa `awk` de cada laço (mawk 1.3.4), na base e no head, com linhas inventadas. Código do `awk`, igual nos dois arquivos:

| Entrada | base | head |
|---|---|---|
| CT-1 vazio, linha em branco, erro sem tabulação | 1 | 1 |
| CT-1 só `skipping` | 0 | 1 |
| `pass` com `skipping`; só `pass` | 0 | 0 |
| pendente com `pass`, com `skipping` ou com os dois | 8 | 8 |
| `pass` e espera de parecer | 3 | 3 |
| `skipping` e espera de parecer | 8 | 8 |
| `pass` com `fail` ou `cancel` | 1 | 1 |
| CT-2 `pass` com `neutral`, `PASS`, `pass ` com espaço ou coluna vazia | 0 | 1 |
| CT-2 check de nome `pass` e resultado `skipping` | 0 | 1 |
| aviso sem tabulação e `pass` | 0 | 0 |

Tabela da skill: `checks:0` e `3` exigem `pass` sem falha; `checks:1` cobre erro, ausência de `pass`, reprovado e desconhecido. São saídas finais: com check pendente, ou só esperas sem `pass`, o laço continua, como a regra 3 e o `envio-longo.md` dizem.

Observação, sem achado: num PR recém-aberto cuja lista tenha só checks pulados, o laço agora sai `checks:1` na hora (antes saía `checks:0`). O erro é para o lado seguro e a tabela manda ler os checks.

## Vermelho antes do verde
`bin/forge-testes --vermelho be2b8b3827ec5d961239712f8e574a3a7d721507 --modulos test_esperar_estado`

```
vermelho: base=be2b8b3827ec head=fa4f8907e3d3 módulos=test_esperar_estado (restrito por --modulos)
revertidos à base: changelog.d/v052-esperar-verde-so-com-pass.md, docs/security/v052-esperar-verde-so-com-pass.md, skills/esperar-estado/SKILL.md, skills/esperar-estado/envio-longo.md
mantidos no HEAD: tests/mutantes/v052-esperar-estado-espera.json, tests/mutantes/v052-esperar-verde-so-com-pass.json, tests/test_esperar_estado.py
tests.test_esperar_estado.LacoDoPr.test_a_skill_diz_o_que_o_checks_1_cobre · H=ok · B=falha · prova (asserção)
tests.test_esperar_estado.LacoDoPr.test_resultado_desconhecido_nunca_da_verde · H=ok · B=falha · prova (asserção)
tests.test_esperar_estado.LacoDoPr.test_so_check_pulado_nao_da_verde · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=27; prova (asserção)=3
```

As linhas `não prova` foram omitidas. Entre elas estão `test_check_cancelado_sai_como_reprovado` e `test_check_pulado_junto_de_pass_segue_verde`, que guardam comportamento já existente e têm mutante declarado. O `head=` é o do parecer de segurança, que só soma um documento ao head de código.
