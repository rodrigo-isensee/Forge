---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-c1-selo-suite-inteira
commit: 5d75e5b711c33c16f00a104b88debc7303d241de
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 · selo da suíte inteira (PR 1583, E1.2813, 1.ª rodada)

- ci: 5d75e5b711c33c16f00a104b88debc7303d241de verde
Run do ci.yml no head, todo verde (suíte 10 partes, mutação das 3 specs do diff, árvore já provada, teto de pulados, instalação 3.14), fora `bateria (pareceres)` já verde, `bateria` e `catraca`. `catraca` e `catraca (conferência)` estão vermelhos por causa do achado A1 (falso positivo da guarda apagada, abaixo).

**afrouxamento real: não.** O diff endurece: o selo `suíte inteira, árvore testada <árvore>` passa a ser exigido também com a árvore do head igual à do commit (antes, a bateria verde sozinha provava), por igualdade exata de nome, sem o nome antigo, e as duas conferências de ancestralidade seguem valendo. Nada afrouxa o que o hook decide; o rótulo `afrouxa-regra` já está no PR e vem da leitura de arquivo de controle (`R-CONFORMIDADE`), não de perda de rigor.

## Achados
- A1 (recomendado) scripts/arvore-testada.py:225 · catraca vermelha: a guarda `if selo:` saiu (agora o selo é exigido sempre) e a ferramenta a lê como apagada sem mutante, sem isenta possível (o nó tem 4 caracteres, mínimo 8). Falso positivo: o mutante que desliga a conferência do selo morre. Decisão do dono (`R-CONFORMIDADE`).

## Critério → teste → resultado
Cortes do pedido (C1.2 a C1.6, S1) na falta de `docs/ux` e de contrato de API; sem UI.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S1-a bateria verde sozinha não prova, nem com árvore igual | `test_arvore_testada` · `test_e14_839_o_selo_nao_afrouxa_o_caminho_da_arvore_igual` | selo ausente | passou |
| C1.2 selo só com modo inteira, saída única, valor fora reprova o job | `test_ci_workflow` · `SeloDaSuiteInteira` (2 testes) | modo fora de `inteira|afetados` | passou |
| C1.3 nome antigo ou grafia diversa não prova | `test_c1_3_nome_antigo_do_selo_nao_prova` (6 grafias × 2 árvores) | espaço, caixa, acento decomposto, sufixo | passou |
| C1.4 abusos do selo valem com árvore igual e diferente | `test_e14_839_sem_selo_ou_selo_que_nao_vale_roda_a_suite_inteira` | duplicado, outro run, outro job, bateria vermelha | passou |
| C1.5 ancestralidade segue com árvore igual | `..._selo_nao_afrouxa...` e `test_qualquer_falta_da_prova...` | base e develop anterior fora do head | passou |
| C1.6 nome do passo no ci.yml igual à constante byte a byte | `test_c1_6_o_nome_do_passo_do_selo_no_ci_yml_e_o_da_constante_byte_a_byte`; `test_suite_partes` · selo no PR | NFC, vírgula, espaços | passou |

## Execução (head 5d75e5b7)
- Afetados à mão: `python3 -m unittest tests.test_arvore_testada tests.test_ci_workflow tests.test_suite_partes` · `Ran 157 tests ... OK`.
- Vermelho antes do verde: `bin/forge-testes --vermelho 39dd2bda296ef12019ed41a835e1775ae2b59781 --modulos test_arvore_testada,test_ci_workflow,test_suite_partes` · `contagem: não prova (passa na base)=149; prova (asserção)=6; prova (exceção)=2`; nenhum teste cai no head. Os 149 que passam na base são anteriores ao pedido.
- Mutantes: `bin/forge-mutante` das três specs, 11 + 16 + 8 = 35 linhas, todas `morreu`, nenhuma sobrevivente (nenhum com sem veredito).
- Cobertura: `bin/forge-mutante --cobertura --base 39dd2bda...` lista só `apagada · scripts/arvore-testada.py:225(base) · selo` (A1) e `texto sem mutante · ci.yml:255`, que é o nome de passo do job de modo, coberto por mutante de nó vizinho. As specs v048 e v0481 foram editadas e os mutantes editados morrem.
- Valor esperado trocado (3 testes, aviso da catraca): mudança de contrato proposital, a bateria sozinha deixou de provar; conferido e justificado.
- Janela de carga: n/a (sem E2E nem velocidade).
