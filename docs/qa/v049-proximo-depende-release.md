---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-proximo-depende-release
commit: 369840837c29c82e6e27a8dd7036155c2ec52871
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-08
---
# QA: v049 · PR 1332 (E1.1025), `forge-check proximo` na marca release não bloqueia pela origem já puxada

- ci: 369840837c29c82e6e27a8dd7036155c2ec52871 verde

Código testado: `36984083` (cópia própria do head remoto). Diff contra a base `545340c1`: `bin/forge-check` (7 linhas), `tests/test_proximo.py`, `tests/mutantes/v049-proximo-depende-release.json`, fragmento de changelog. `gh pr checks 1332`: tudo verde no head fora `bateria`, `catraca` e `bateria (espera parecer)`, que esperam parecer e rótulo. À mão, só `tests.test_proximo`, `FORGE_SUITE_PROCS=1`, e os mutantes.

Decisão do autor revisada (origem = primeiro ID do `Depende de:`): coerente com o teste das duas dependências; só a origem é aliviada e a outra segue exigindo Pronto. Aceita.

## Achados
- A1 (recomendado) tests/test_proximo.py:552 · o diff troca `IMPLEMENTAR = "..."` por `IMPLEMENTAR ="..."` (espaço perdido), linha sem relação com o pedido; reverter depois do merge.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Marca com origem em Em andamento/Code review/QA/Aguardando validação/Pronto não bloqueia | `test_marca_com_origem_puxada_nao_bloqueia` | título com limite de WIP | passa; falha na base |
| Pedido comum segue exigindo Pronto | `test_pedido_que_nao_e_marca_segue_exigindo_pronto` | não-marca | passa |
| Origem sem cartão ou em coluna não puxada bloqueia | `test_marca_com_origem_sem_cartao_ou_nao_puxada_bloqueia` | vazio, Entrada, Pronto para fazer, Bloqueado, cartão de outro pedido | passa |
| Só a origem é aliviada | `test_marca_com_duas_dependencias_so_a_origem_e_aliviada` | 2ª dependência | passa; falha na base |
| Nome parecido não é marca (fullmatch) | `test_nome_parecido_com_marca_nao_e_marca` | prefixo, sufixo, 4 segmentos | passa |
| Marca sem dependência não quebra | `test_marca_sem_dependencia_nao_quebra` | sem origem | passa |

## Provas
- `python3 -m unittest tests.test_proximo`: Ran 44 tests, OK.
- `bin/forge-testes --vermelho 545340c1 --modulos test_proximo`: `vermelho: base=545340c10540 head=369840837c29`; `contagem: não prova (passa na base)=42; prova (asserção)=2`. Os dois que provam são os da correção; os outros quatro novos são guardas de regressão que passam na base por desenho (o comportamento antigo já bloqueava).
- `bin/forge-mutante tests/mutantes/v049-proximo-depende-release.json`: `M1 · morreu · bin/forge-check:9738`, `M2 · morreu · bin/forge-check:9740`, `M3 · morreu · bin/forge-check:9318`.
- `bin/forge-mutante --cobertura --base 545340c1`: `coberta` para as linhas 9738 e 9740; nenhuma linha de guarda sem mutante.
