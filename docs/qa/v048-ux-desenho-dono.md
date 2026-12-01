---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-ux-desenho-dono
commit: 80365f2a0751653032b2d5ae8619934940151390
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 desenho do dono como fonte da tela (PR 1073, E14.860)

- ci: 80365f2a0751653032b2d5ae8619934940151390 verde

CI do head: `gh pr checks 1073`; tudo `pass` fora os `skipping` de push na develop e `bateria (espera parecer)`, que espera este parecer.

Diff contra a develop: `skills/ux-design/SKILL.md` (aponta o subarquivo), `skills/ux-design/desenho-do-dono.md` (novo, 4 regras), `tests/test_orcamento_instrucao.py` (classe `DesenhoDoDono`), fragmento de changelog. Sem código de controle (sem `bin/`, `hooks/`, `.githooks/`): não há mutantes a declarar.

A linha "validação do usuário no protótipo é o ponto de compromisso" saiu da SKILL.md; a regra segue em `agents/ux-designer.md:17`, onde o invariante de `tests/config.json` a guarda (perda só de duplicata, não de regra).

## Vermelho antes do verde
`bin/forge-testes --vermelho e83f64032cd9abe99dbdc84648a92a3b41ecf99a --modulos test_orcamento_instrucao`:
```
vermelho: base=e83f64032cd9 head=80365f2a0751 módulos=test_orcamento_instrucao (restrito por --modulos)
test_skill_aponta_o_subarquivo_que_existe · H=ok · B=falha · prova (asserção)
test_subarquivo_traz_as_quatro_regras · H=ok · B=erro · prova (API ausente)
test_ux_designer_nao_carrega_o_subarquivo · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=9; prova (API ausente)=1; prova (asserção)=1
```
O terceiro é guarda de orçamento (saldo zero: o ux-designer não carrega o subarquivo); passa na base por desenho e protege contra regressão futura. Os dois que provam cobrem o apontamento e o texto das quatro regras.

Local: `python3 -m unittest tests.test_orcamento_instrucao` · 11 testes, OK. `forge-check docs`: ok.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Skill aponta o subarquivo que existe | test_skill_aponta_o_subarquivo_que_existe | arquivo ausente | passou, vermelho na base |
| Quatro regras presentes (fonte da verdade, casca, comparação, bloqueio sem comparação) | test_subarquivo_traz_as_quatro_regras | trecho removido | passou, vermelho na base |
| Saldo zero no ux-designer | test_ux_designer_nao_carrega_o_subarquivo | orçamento do agente | passou (guarda) |
