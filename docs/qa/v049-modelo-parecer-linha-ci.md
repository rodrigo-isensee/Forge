---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-modelo-parecer-linha-ci
commit: 1f96525e683c5cd5124946bd91f31551a832f7aa
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1467, E1.2061, modelos de parecer com a linha de prova do CI)

Classe documental com teste de estrutura (sem guarda em código). Head `1f96525e`, base `1445504e`, 1ª rodada. O head remoto `00eb0113` só soma o parecer de review (docs/reviews/).

- ci: 1f96525e683c5cd5124946bd91f31551a832f7aa verde

## Escopo conferido
Diff `1445504e..1f96525e`: 5 arquivos, 40 linhas: os dois modelos (`templates/projeto/docs/reviews/_modelo.md`, `templates/projeto/docs/qa/_modelo.md`, +4 cada), a classe `ModelosLinhaDoCI` em `tests/test_modelos_parecer_avisos_2.py`, a spec `tests/mutantes/v049-modelo-parecer-linha-ci.json` e o fragmento `changelog.d/`. Nenhuma linha de guarda mudada (só texto de modelo e teste).

## Critério → teste → resultado
Obrigação (E1.2053): cada modelo ensina a linha `- ci: <sha40> verde` sozinha na linha, com o comentário na linha de baixo; opcional fora do Forge.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Linha de prova exatamente uma vez, sozinha, nos dois modelos | `ModelosLinhaDoCI.test_linha_do_ci_sozinha_e_comentario_na_linha_de_baixo` (regex `^- ci: <sha40> verde$`, 1 ocorrência por modelo) | sem texto depois de `verde`; nem zero nem duas linhas | passou; cai sem a linha em qualquer dos dois modelos (LC1 e LC1b) |
| Frase "comentário na linha de baixo" presente nos dois | mesmo teste (`assertIn`) | n/a | passou |
| Compatibilidade com a regex `PROVA_DO_CI` (`bin/forge-check:2569`, `^- ci: <40 hex> verde[ \t]*$`) | leitura contra o código | o placeholder `<sha40>` não casa com 40 hex: o modelo copiado sem preencher não conta como prova | conferido: a forma ensinada é a que a regex lê; o texto do modelo manda nada depois de `verde` |
| Neutralidade e não duplicação de regra (R-NEUTRO; PARECER-LE-O-CI citado pelo ID) | `tests.test_forge.AntiDuplicacao` e `Neutralidade` (sem `-I`) | termo de projeto, texto de regra copiado | `Ran 5 tests ... OK` |
| Resto da classe de avisos intacto | `tests.test_modelos_parecer_avisos_2` | n/a | `Ran 6 tests ... OK` |

## Provas rodadas nesta cópia (`/root/.forge-contrib/wt/v049-modelo-parecer-linha-ci-qa-engineer`)
- CI do `1f96525e` verde (run 49230613321: as 10 partes da suíte, `bateria (passos)`, `(pareceres)`, `(python 3.14)`, `(verificações longas)`, `instalação`, `catraca`, `catraca (conferência)`, `teto de pulados`). `gh pr checks 1467` no head `00eb0113`: tudo `pass`; os `skipping` são de push na develop. Nada de suíte rerrodada aqui.
- Vermelho antes do verde (`bin/forge-testes --vermelho 1445504e897e81d21beddbbb61ffaf3547f1d38e --modulos test_modelos_parecer_avisos_2`, saída 1 só porque os 5 testes herdados passam na base): `vermelho: base=1445504e897e head=00eb0113bafd`; `ModelosLinhaDoCI.test_linha_do_ci_sozinha_e_comentario_na_linha_de_baixo · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=5; prova (asserção)=1`. O teste novo da entrega prova; os 5 "não prova" são de classes que já existiam.
- Mutante LC1: `bin/forge-mutante tests/mutantes/v049-modelo-parecer-linha-ci.json` recusou antes de rodar: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Feito à mão, numa chamada literal (apagada a linha `- ci: <sha40> verde` do modelo de review, equivalente ao `de`/`para` da spec; `sed -i` avisou de permissões e aplicou): `AssertionError: 0 != 1 : templates/projeto/docs/reviews/_modelo.md`, `FAILED (failures=1)`: LC1 morto. Arquivo restaurado com `git checkout --`, árvore limpa, teste de novo `OK`.
- Mutante extra LC1b (o mesmo no modelo de QA, que a spec não cobre): `AssertionError: 0 != 1 : templates/projeto/docs/qa/_modelo.md`, `FAILED (failures=1)`: morto; restaurado, `OK`.
- Janela de carga: sem `cpu.pressure` no cgroup (PSI desligado); `cpu.stat` no início `usage_usec 401105241175`, fim `401122487543`; `nr_throttled` no fim 716700, `throttled_usec` 35980755570 (acumulados do container). Rodada de poucos segundos, sem teste de velocidade nem E2E no escopo.

## Achados
- A1 (recomendado) tests/mutantes/v049-modelo-parecer-linha-ci.json:3 · a spec tem só LC1 (modelo de review); falta o mutante do modelo de QA (apagar a linha lá). Morre pelo mesmo teste (provado à mão, LC1b), mas a lista não o declara.
