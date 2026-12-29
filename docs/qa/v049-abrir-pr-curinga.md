---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-curinga
commit: 01400bf897864a2c266d918213de1c4ae4bd0598
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049, etapa E1.4346 (PR 1904, o que mudou desde 3a7baabc)

- ci: 01400bf897864a2c266d918213de1c4ae4bd0598 verde

Lido nos check-runs do sha: suíte (10 partes), mutação (lista e 6 specs do diff), instalação, teto de pulados e conferência da catraca verdes. Fora disso, só os portões de parecer e de rótulo.

afrouxamento real: não. A decisão do hook para quem não tem o papel é a mesma do parecer anterior: mudou só a forma de casar o curinga, e a comparação com a função de antes não achou linha que deixasse de casar. As duas comparações apagadas são código substituído pela biblioteca padrão; a falta de mutante para elas é a exceção a `R-QA` que o dono autorizou para este PR, declarada no título.

## Critério → teste → resultado
Em `tests/test_conformidade_abrir_pr_papel.py`, 9 testes, todos verdes no head (`Ran 9 tests in 71.709s`, `OK`).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem o papel, o curinga segue recusado, nos dois modos | `test_projeto_recusa_cada_grafia_de_quem_nao_tem_o_papel`, `test_sessao_do_forge_recusa_cada_grafia_de_quem_nao_tem_o_papel`, `test_todo_papel_fora_da_politica_e_recusado_nos_dois_modos` | papel fora da política | passou |
| O tech-lead segue abrindo, nos dois modos | `test_o_tech_lead_segue_abrindo_nos_dois_modos` | mesmas grafias | passou |
| Leituras comuns seguem livres, nos dois modos | `test_ler_procurar_ou_citar_passa_nos_dois_modos` | busca, teste do shell, `case`, lista | passou |
| Mesmo casamento de antes | `test_o_curinga_casa_o_nome_sem_caixa_e_com_o_colchete_como_um_caractere` | vazio, colchete sem fecho, caixa | passou |
| Custo limitado | `test_o_casamento_de_curinga_tem_custo_limitado` | padrões de 20 mil caracteres | passou |
| Curinga longo não muda a decisão da linha, nos dois modos | `test_o_curinga_longo_nao_muda_a_decisao_da_linha` | prazo de produção, leitura e ação barrada | passou |

## Cenários e resultado real

**Teste novo contra a função de antes (cópia descartável, só o casamento de curinga trocado):** `test_o_curinga_longo_nao_muda_a_decisao_da_linha` saiu com `FAILED (failures=12)`, 12 dos 16 subcasos, nos modos projeto e forge. As falhas mostram a recusa por prazo (`R-CONFORMIDADE: o hook não decidiu em 3 s`) onde se esperava a leitura livre ou a recusa por `R-VERIFY`; no modo forge, duas leituras passaram só com aviso de prazo no registro. O uso com muitas palavras curtas passa nas duas funções.

**Vermelho pela ferramenta:** não deu veredito e não conta como prova.

```
vermelho: [1/1] test_conformidade_abrir_pr_papel H 200.4 s, B 600.1 s; 810 s no total
vermelho: base=3a7baabc7b21 head=01400bf89786 módulos=test_conformidade_abrir_pr_papel (restrito por --modulos)
test_conformidade_abrir_pr_papel · sem veredito (prazo, sinal ou executor sem registro em B)
contagem: sem veredito=1
```

Na base o módulo estourou os 600 s. A leitura provável é o teste de custo, que mede o tempo só depois que o casamento volta: uma regressão desse tipo o deixa preso até o prazo de fora, em vez de falhar na asserção. A prova do vermelho é a da cópia, acima, e os mutantes do CI.

**Comparação da função de antes com a de agora:** 3.071.652 pares (todos os padrões de até 5 caracteres de um alfabeto com os sinais do curinga, mais 60 mil sorteados sobre os nomes que o hook protege, semente 1904). Casava antes e não casa agora: 0. Não casava e casa agora: 0. Fora da amostra, há uma diferença: `*` e `?` agora casam quebra de linha. Ela só faz casar mais, e os nomes protegidos não têm quebra de linha.

**Mutação:** a do CI do sha, por ordem do brief. `bin/forge-mutante --cobertura --base e1f7809d9d24a7a6d1479ca8fee28b936e2d2735` sai com 1 só pelas duas comparações apagadas (`c == '?'` e `c == '*'`), que são as da exceção; as condições mudadas que restam têm mutante declarado. As specs reescritas continuam derrubando o casamento de `*` e de `?`.
