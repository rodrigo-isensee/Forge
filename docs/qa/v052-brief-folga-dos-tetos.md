---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-brief-folga-dos-tetos
commit: af84483806dbc3bb9879db18248e3d8074f48b23
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, o brief mostra a folga dos tetos e confere o Bash do destino (E900.1292, PR 2031)

Aprovado, com dois recomendados. Base-sha `01d3db6d1c4901a9d2d702d1fcd9833e11b581e0`. O cartão BRIEF-SEM-PR-PROVA-PENDENTE pode fechar com este PR, e os dois recomendados viram cartão.

- ci: af84483806dbc3bb9879db18248e3d8074f48b23 verde

Lido por `gh pr checks 2031` no head: 25 `pass`, 5 `skipping` e 4 `pending`; os pendentes são os que esperam o parecer ou o rótulo. A parte 7/10 passou na repetição (a 1.a tentativa caiu por sinal 9, sem teste reprovado).

afrouxamento real: não. Nada deixa de ser recusado; há uma recusa nova, e a spec antiga de mutação só acompanha o trecho renomeado.

## Achados

- A1 (recomendado) bin/forge_tamanho.py:231 · a folga ignora o teto de soma por agente: skills/kanban-scrum/SKILL.md sai "cabem 2901", mas o total que o jarvis carrega só aceita mais 2. Correção: mostrar o menor dos dois, ou avisar na linha que há teto de soma.
- A2 (recomendado) bin/forge-check:12592 · a recusa olha só o tipo da etapa: etapa codigo que manda rodar git push e forge-check gera brief para ux-designer (rc 0), com a linha que passa os comandos a quem delegou.

## Critério → teste → resultado
| Critério (cartão) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem PR, as provas que o leem saem pendentes | CT-01 | branch sem PR e com PR | passou |
| Spec de mutação numerada e caminhos inteiros no escopo | CT-02 | spec `-N` sem a principal declarada | passou |
| Papel sem Bash não recebe etapa de git, forge-check ou envio | CT-03, CT-04 | cada etapa, papel com e sem Bash | passou, com A2 |
| O brief traz a folga dos tetos dos textos | CT-05, CT-06 | no teto, um a mais, um a menos | passou, com A1 |
| O comando do `brief selar` acha os pareceres pelo pedido | CT-07 | branch sem parecer | passou |
| Usos comuns seguem selando | CT-08 | código, review, QA, desenho | passou |

## Cenários e resultado real
Uso feito com o `forge-check` da cópia, em repositórios descartáveis e, sem gravar, sobre o pedido real.

- CT-01: `brief gerar --etapa codigo` numa branch local sem PR marcou `pendente até o PR` nas duas provas que leem o PR; na branch deste PR, nenhuma.
- CT-02: lido no código (`SPEC_N` e `realinhado_do_declarado`): a spec numerada passa no escopo quando a principal está declarada. Este PR não muda o trecho.
- CT-03: `software-architect` e `ux-designer` recusados (rc 1) em `review`, `seguranca`, `qa`, `pr`, `merge-integracao` e `pedido-de-merge-ao-dono`; a mensagem nomeia o papel, a etapa e manda passar a um papel com Bash.
- CT-04: os mesmos dois em `codigo`, ou sem `--etapa`, saem com rc 0, a linha "este papel não tem Bash" e só a prova de arquivo. `qa-engineer` não é recusado por falta de Bash.
- CT-05: os 42 arquivos com teto no Base-sha, citados numa etapa: 42 linhas, nenhuma diferença da conta feita à parte sobre `git show` (teto menos caracteres; nos agentes, o mais apertado das duas fontes). Dez estão no teto e saem "cabem 0".
- CT-06: com teto menos 1, teto, teto mais 1 e teto mais 250: "cabem 1", "cabem 0", "acima do teto em 1" e "acima do teto em 250".
- CT-07: `test_forge_check_pr_parecer` cobre o comando como o `selar` o imprime (verde no CI). Numa branch sem parecer na ref, a saída continua nomeando o slug em "sem parecer".
- CT-08: brief gerado pela base e pelo head, preenchido e selado: `brief selar` rc 0 nos dois em `codigo`, `review`, `qa` e desenho. A diferença é a linha da folga (com teto citado) e, no desenho, a linha do papel sem Bash sem as formas de commit. A volta não muda: `gerar_volta` retorna antes do trecho novo e o diff não a toca.

## Vermelho antes do verde e mutação
`bin/forge-testes --vermelho 01d3db6d1c4901a9d2d702d1fcd9833e11b581e0 --modulos test_folga_dos_tetos,test_brief_gerar_sem_bash`:

```
vermelho: base=01d3db6d1c49 head=af84483806db módulos=test_folga_dos_tetos,test_brief_gerar_sem_bash (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge_tamanho.py, changelog.d/v052-brief-folga-dos-tetos.md
contagem: não prova (passa na base)=5; prova (API ausente)=9; prova (asserção)=2
```

Os 5 que passam na base já existiam. `python3 -m unittest tests.test_folga_dos_tetos`: 8 testes, OK.

`bin/forge-mutante --cobertura --base <Base-sha>`: toda condição mudada está coberta ou isenta com motivo. A rodada dos mutantes é a do CI (`mutação (specs do diff)`, as duas specs em `pass`); não foi repetida à mão.

## O que não foi verificado
A suíte inteira (só no CI) e o `forge-check pr --previo` depois do commit, que fica para o envio conjunto.
