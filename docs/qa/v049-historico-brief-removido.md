---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-historico-brief-removido
commit: a0806ed24ff531f970c15dcb3ca328bc75a3da5a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 historico-brief-removido (PR 1171, E1.131)

- ci: a0806ed24ff531f970c15dcb3ca328bc75a3da5a verde

Escopo: I-213, `remove_linha_protegida` em `hooks/conformidade.py` passa a normalizar o caminho (`normpath(join(cwd, expanduser(caminho)))`) antes do regex do pedido (`R-CONFORMIDADE`, HISTORICO-SEM-REMOVER-SELO). Plano nascido do brief, sem ler o código antes: S3, S5 e Write sem a linha pelos caminhos com `//`, `./` e `../` recusam; o acréscimo de outras linhas segue livre; caminho com `~` e absoluto.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| S3 (Edit tira a linha com o fim de linha) por `//`, `./`, `../` | `test_caminho_nao_normalizado_nao_tira_a_linha` (S3-*) | caminho não canônico | passou: recusa (rc 2, com o motivo) |
| S5 (Edit com `new_string` vazio) pelos 3 caminhos | idem (S5-*) | caminho não canônico | passou |
| Write sem a linha pelos 3 caminhos | idem (write-*) | caminho não canônico | passou |
| Acréscimo de outra linha pelos 3 caminhos segue livre | idem (acrescenta-*) | falso positivo | passou: rc 0 |
| Caminho absoluto, `~` e `../` relativo ao cwd | sonda manual de `remove_linha_protegida` com a pasta diferente da do pedido | `~`, absoluto, relativo | absoluto, `//`, `../` e `~`: tira=True (recusa); acrescentar=False (livre) |
| Os outros testes do módulo seguem verdes | `HistoricoSemRemoverSelo` (4 testes) | regressão | passou: Ran 4 tests, OK |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos tests.test_historico_sem_remover_selo`, rc=0): `vermelho: base=55810d1cf344 head=a0806ed24ff5 módulos=test_historico_sem_remover_selo`; revertidos à base: `hooks/conformidade.py` e o fragmento do changelog; `test_caminho_nao_normalizado_nao_tira_a_linha · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=3; prova (asserção)=1`.
- Mutantes (`bin/forge-mutante tests/mutantes/v049-historico-brief-removido.json`, rc=0): `HN-M1 · morreu · hooks/conformidade.py:1753`; `HN-M2 · morreu · hooks/conformidade.py:2524`. Carga conferida antes de cada teste pesado (rc=0, abaixo de 8).
- Cobertura (`bin/forge-mutante --cobertura --base origin/develop`): a condição mudada (`hooks/conformidade.py:2524`) está coberta por HS-M10 e HN-M2; a linha de guarda nova (normpath, 1753) tem HN-M1. Nenhuma guarda mudada sem mutante. A troca do `de` em HS-M10 só acompanha a nova assinatura.
- CI do head a0806ed2 (`gh pr checks 1171`): as 10 partes da suíte, a instalação, as verificações longas, pareceres, passos e teto de pulados verdes; pendentes só os dois checks que esperam o parecer e o rótulo do dono (G3). Suíte inteira não rodada à mão.
- Fora do diff e não testado: links simbólicos (o código declara "sem realpath: custo do corpus"; a função vizinha de acréscimo normaliza do mesmo jeito).
