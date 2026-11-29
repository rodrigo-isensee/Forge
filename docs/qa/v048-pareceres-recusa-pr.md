---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-pareceres-recusa-pr
commit: cd4eadc7a21148819ff226a1858165e21896c860
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: pareceres-recusa-pr (E14.103, C2A-RECOMENDADOS)

- ci: cd4eadc7a21148819ff226a1858165e21896c860 verde

## Critério → teste → resultado
Obrigação (E14.97): `agregado` lê os statuses pela leitura única `statuses_de`, no repositório do `origin`, e não por uma segunda leitura com o `{owner}/{repo}` do `gh`; entrada válida não muda.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| leitura única no repositório do origin | Agregado.test_le_pela_leitura_unica_no_repositorio_do_origin | chamada `api --hostname github.com --paginate --slurp repos/dono/repo/...` | passou |
| entrada válida inalterada | os 156 testes existentes do módulo (agregado, ler, agregar, publicar) | página 2, item não objeto, statuses ilegíveis | passaram |

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_pareceres`: 157 testes, OK.
- vermelho: base=0885e4f8ba32 head=cd4eadc7a211 módulos=test_forge_pareceres; `Agregado.test_le_pela_leitura_unica_no_repositorio_do_origin · H=ok · B=falha · prova (asserção)`; contagem: não prova (passa na base)=156; prova (asserção)=1; nenhum cai no HEAD. Os 156 que passam na base mostram que nada muda para entradas válidas.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-pareceres-recusa-pr.json` rc 0: `M1 · morreu · bin/forge_pareceres.py:168`. Realinhadas (`v0481-g2-1-publicar.json` e `-publicar-5.json`), rc 0: M6 morreu · :229 (asserção); M27 morreu · :231 · (erro). Os demais da spec, sem sobrevivente.
- M27 morre por erro: com `if True` um item que não é objeto passa por `statuses_de` e a leitura seguinte (`s.get`) levanta AttributeError; o teste declarado passa sem o mutante, e o erro é a falha observável da guarda (mesmo padrão de M24, M25 e M28). Avaliado: aceito, a guarda é real e o teste a protege.
- Diferença lida no diff: a mensagem da recusa agora traz o sha (`statuses de <sha7> ilegíveis (M19.1)`), e o `agregado` passa a depender de `repositorio_do_remoto`, que o `ler` e o `agregar` já exigem; origin fora das formas recusa em ambos. Nada para entrada válida.
- CI do head: suíte 1 a 5/5, bateria (python 3.14), pareceres, passos, verificações longas, instalação e teto de pulados verdes; as duas catracas esperam o parecer, fora da leitura (PARECER-LE-O-CI).
