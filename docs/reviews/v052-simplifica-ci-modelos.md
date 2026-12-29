---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-simplifica-ci-modelos
commit: dfb5313b36b404669d1f9db24743f0092cdc1eff
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v052, modelos de parecer e filtros do espera.yml (E900.594, PR 1925)

## Achados
- A1 (recomendado) templates/projeto/docs/reviews/_modelo.md:36 · "descendente que só acrescenta pareceres" é mais largo que a ferramenta: `PASTAS_DOS_PARECERES` (bin/forge-check:2696) aceita só docs/reviews/, docs/qa/ e docs/security/; com parecer em docs/devops/ a linha é recusada. Citar as três pastas; idem no modelo de QA.

## Parecer
Aprovado. O diff faz o que o item pede, num comportamento de documentação e teste, sem código de produção.

- ci: dfb5313b36b404669d1f9db24743f0092cdc1eff verde

O `gh pr checks 1925` foi lido uma vez, com o head igual ao `commit:`: suíte (10 partes), mutação da spec do diff, instalação e catraca verdes; pendente só o agregador que espera o parecer.

afrouxamento real: não. O `espera.yml` e o `forge-check` não mudam, nenhum caminho de `PROTEGIDOS` (tests/catraca.py:48) está no diff, nenhuma asserção, regra ou mutante saiu, e o `gh` falso antigo segue nos casos que já o usavam. O texto novo dos modelos só restringe quando a linha pode ser gravada.

### Itens do lote
| Item | Situação |
|---|---|
| Forma do run cancelado nos modelos de review e de QA | no diff, com teste contra a expressão do próprio `forge-check` |
| Comentário que não ressalva o verde | no diff, nos dois modelos, com teste |
| Filtros do `espera.yml` com o `jq` real | no diff, classe `FiltrosComJqReal` e 5 mutantes |
| Linha do devops sobre os testes que leem o workflow | no diff |
| Pronto das stacks | fora: outro comportamento, vai em PR próprio (brief do autor) |
| Aviso em `bin/forge-testes` | fora: espera outro PR no mesmo arquivo (brief do autor) |

O corpo do PR não diz os dois itens que ficaram fora; o motivo fica registrado aqui.

### O que foi conferido
- **Modelos × ferramenta:** a forma `- ci: <sha40> verde via <sha40>` casa com `PROVA_DO_CI_VIA` (bin/forge-check:2695); a linha `- ci:` do modelo segue única; os checks que a nota deixa de fora são os de `CHECKS_FORA_DA_LINHA_DO_CI`. A diferença de alcance está no A1; a ferramenta falha fechada, então não há aprovação indevida.
- **Filtros:** o script do job roda inteiro e o `--jq` da chamada vai ao `jq` do sistema. Os casos cobrem job não verde, contexto alheio, ordem dos sinais e lista vazia, nos dois fluxos. Sem `jq`, o teste falha, não pula. O `gh` usa um `jq` embutido, e o PR declara esse limite.
- **Devops:** `bin/forge-testes --listar .github/workflows/espera.yml`, rodado na cópia, dá um plano dirigido que inclui `test_espera_amarela`. As frases encurtadas no arquivo não tiraram regra.
- **Tamanho e commits:** 122 linhas somadas, quase todas de teste e documentação; três commits coerentes, com fragmento de changelog.

### Rodado aqui
- `tests/test_espera_amarela.py`: 22 testes, OK.
- `tests/test_modelos_parecer_avisos_2.py`: 7 testes, OK.
- Suíte inteira e mutação: não rodadas aqui; valem as do CI.
