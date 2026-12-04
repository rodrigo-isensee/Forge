---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-historico-brief-removido
commit: 5613cd8197e1f4f7650e3dc93ee2c9a160ca884c
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-04
---
# QA: v049 historico-brief-removido (PR 1171, E1.148, volta 1)

- ci: 5613cd8197e1f4f7650e3dc93ee2c9a160ca884c verde

Escopo da volta (`forge-check parecer delta`, intervalo a0806ed2..5613cd81): `hooks/conformidade.py` (`remove_linha_protegida` e `acrescenta_linha_de_portao` passam a ler o caminho real por `realpath_pela_pasta`, sobre o caminho juntado à pasta do hook), o teste novo, 4 mutantes novos e o fragmento do changelog. Fora do delta nada se relê; a aprovação anterior (a0806ed2) cobre `//`, `./` e `../`.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Atalho simbólico de arquivo para o pedido recusa (Edit que tira, Write sem a linha) | `test_link_e_caminho_relativo_nao_tiram_nem_acrescentam_a_linha` (S1, S4) | atalho de arquivo | passou: rc 2 com o motivo |
| Atalho simbólico de pasta para `docs/pedidos` recusa | idem (S2, S15) | atalho de pasta | passou |
| Caminho relativo ao `cwd` do hook recusa (tirar e pôr) | idem (relativo, poe-relativo) | relativo | passou |
| Acréscimo à mão de `brief selado` por atalho de arquivo, de pasta e relativo recusa | idem (poe-*) | guarda irmã | passou: "escrita à mão" |
| Acréscimo livre segue: nota pelo atalho e atalho para fora do pedido | idem (livre-nota-link, livre-fora) | falso positivo | passou: rc 0 |
| Sessão do Forge por atalho de arquivo e de pasta | idem (S14, S15) | sessão | passou |
| Os outros 4 testes do módulo | `HistoricoSemRemoverSelo` | regressão | passaram |

## Evidências
- Vermelho antes do verde (`bin/forge-testes --vermelho a0806ed24ff531f970c15dcb3ca328bc75a3da5a --modulos test_historico_sem_remover_selo`, rc=0): `vermelho: base=a0806ed24ff5 head=5613cd8197e1 módulos=test_historico_sem_remover_selo`; `test_link_e_caminho_relativo_nao_tiram_nem_acrescentam_a_linha · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=4; prova (asserção)=1` (os 4 são herdados da aprovação anterior).
- Mutantes (`bin/forge-mutante tests/mutantes/v049-historico-brief-removido.json --base a0806ed24ff531f970c15dcb3ca328bc75a3da5a`, rc=0, carga abaixo de 8 conferida antes): `base=a0806ed24ff531f970c15dcb3ca328bc75a3da5a mb=a0806ed24ff531f970c15dcb3ca328bc75a3da5a rev=5613cd8197e1f4f7650e3dc93ee2c9a160ca884c`; HN-M1 a HN-M6 `morreu` (1754, 2525, 1754, 1754, 1700, 1700). Duas linhas de guarda mudadas no diff (1700 e 1754), cada uma com mutante de atalho (M3, M5) e de relativo (M4, M6).
- CI do head 5613cd81 (`gh pr checks 1171`): as 10 partes da suíte, instalação, verificações longas, pareceres, passos, python 3.14 e teto de pulados verdes; `catraca` e `bateria` esperam parecer e rótulo (G3). Suíte inteira não rodada à mão.
- A pendência da aprovação anterior (atalhos simbólicos fora do diff, não testados) está fechada: atalho de arquivo e de pasta agora têm teste e mutante.
