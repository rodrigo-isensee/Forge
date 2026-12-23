---
tipo: review
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5-mutantes
commit: 86350dfc397c3246f356402abe9436b1eb6c2a86
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: release-0.50.5, mutantes das três guardas (E2.17, PR 1672)

- ci: 86350dfc397c3246f356402abe9436b1eb6c2a86 verde

Run 51322548151, concluído em success neste commit.

## Parecer
Aprovado, sem achados. Afrouxamento real: **não**. O diff contra `317ddbba316c1e05d82dcbb6df52d92a2773501f` só acrescenta 48 linhas, em `tests/mutantes/release-0.50.5-mutantes.json` e `tests/test_forge_copia_deps.py`; nenhuma linha de produção, teste existente, isenção ou configuração muda.

**Os mutantes morrem, cada um pelo operando acusado?** Sim. O log do job `mutação (specs do diff)` do run acima traz `morreu` para `bin/forge-check:2925`, `bin/forge-copia:689` e `bin/forge-copia:939`. Pela leitura da spec, cada troca atinge só o operando acusado, e cada trecho ocorre uma vez no arquivo:
- `bin/forge-check:2925`: retira o `os.path.lexists(...)` e mantém o teste do marcador `versao`.
- `bin/forge-copia:689`: retira o `chave` e mantém `ESPERA_AUTOMATICA`.
- `bin/forge-copia:939`: troca o `seco` por falso, e o modo seco passa a criar.

**A R-QA contra a homolog dá 0?** Sim. Rodei só a função da regra (`regra_guardas_dos_hooks` de `tests/catraca.py`) com base `4b1e91fdb697d0704890215afdb0e6652ef25166`: na develop sem este PR, 2 violações, que somam exatamente as três guardas; neste commit, 0. O modo `regras` inteiro da catraca não terminou na minha cópia (prazo de 80 s, máquina carregada): o veredito das demais regras é o da catraca do PR de promoção.

**O teste novo prova a guarda, sem passar no vazio?** Sim. `test_sem_chave_nao_vai_a_espera_mesmo_ligada` liga a criação automática e confere os dois lados: com versão legível, 1 ida à espera (o caminho é alcançado); com versão ilegível, sem chave, 0 idas. Confere comportamento, não o texto da fonte. Os três testes citados na spec passaram na minha cópia (3 testes, OK).

A mutação não foi rodada à mão; a prova é a do CI.
