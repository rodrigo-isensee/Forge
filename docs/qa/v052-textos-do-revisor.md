---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-textos-do-revisor
commit: c5522603a813854ecbfc87e2281709c5777cc90b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, textos do revisor e do integrador (PR 1943, E900.694)

- ci: c5522603a813854ecbfc87e2281709c5777cc90b verde
(`gh pr checks 1943`: tudo passou ou foi pulado; o único pendente é o check exigido `bateria`, que espera este parecer.)

afrouxamento real: não. O diff muda só texto (`agents/tech-lead.md`, `skills/checagem-do-brief/por-tema.md` e um fragmento de changelog); nenhum código, hook, teste ou `tests/config.json` muda. A frase do CI vermelho restringe o revisor. A do fechamento indica a cópia cujos arquivos a própria ferramenta já exige.

## Achados
- A1 (recomendado) skills/checagem-do-brief/por-tema.md:9 · A frase não diz o destino de um bloqueante visto no diff quando o CI também está vermelho por causa alheia: ao pé da letra, só o check é relatado e o achado fica sem parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Frase do `forge-mutante` leva ao resultado | CT-01 a CT-03 | pasta atual | passou |
| Frase do fechamento leva ao resultado | CT-04, CT-05 | `bin/forge-check` diferente do da `develop` | passou, até o ponto descrito |
| Frase do CI vermelho é coerente com o portão | CT-06 | CI pendente x vermelho | passou, com A1 |
| Trechos encurtados mantêm a regra | CT-07 | teto do arquivo | passou |
| Testes que prendem o texto passam sem mudança | CT-08 | n/a | passou |

## Cenários e resultado real
Experimentos em clone descartável; o `forge-fechar` só com `--dry-run`.

- CT-01: `forge-mutante -C <cópia> --cobertura ...` saiu 2 (`unrecognized arguments: -C`): não há opção de pasta.
- CT-02: `forge-mutante --cobertura --base <Base-sha>` chamado de outro clone saiu 0 e mostrou o `rev=` desse outro clone, não o da entrega. É o erro silencioso que a frase evita.
- CT-03: o mesmo comando com a cópia como pasta atual saiu 0 com `rev=c5522603a813854ecbfc87e2281709c5777cc90b`.
- CT-04: numa branch que muda o `bin/forge-check`, o `forge-fechar` da própria branch recusou (`o forge-check ao lado ... difere do bin/forge-check da origin/develop`).
- CT-05: de uma cópia destacada na `origin/develop`, o mesmo comando passou dessa conferência e usou o `forge-check` da cópia destacada. Parou adiante porque o ambiente do experimento não achava o arquivo do pedido; a repetição com a pasta dos pedidos foi barrada por um hook e não foi refeita. Os passos seguintes do fechamento não foram exercitados.
- CT-06: a frase segue a de CI pendente no mesmo item e é compatível com a exigência de CI verde para aprovar (PARECER-LE-O-CI, `R-REVIEW`). Sem parecer no head, o portão continua sem liberar o merge. Conferido por leitura.
- CT-07: comparação frase a frase do diff de `agents/tech-lead.md`. Permanecem as regras de leitura do review, o que o fechamento não faz (portão, rótulo, main), o momento da correção, o PR em rascunho, a condição de saída da espera, o limite de ajuste trivial e as citações de skill (agora pelo nome). Nenhuma regra com ID saiu.
- CT-08: `python3 -m unittest tests.test_jarvis_nucleo tests.test_modelos_citados`: 50 testes, `OK`. O diff não toca `tests/`. A suíte inteira é a do CI citado acima.

Sem teste novo nem pedido de controle: vermelho antes do verde e mutantes não se aplicam.
