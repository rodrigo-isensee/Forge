---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-auxiliar-c2
commit: 88ab1f8e9bb188e6836ab90eaf7d2b5f6ae20496
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-fechar-auxiliar-c2 (E14.537, 1ª rodada, PR 1034)

- ci: 88ab1f8e9bb188e6836ab90eaf7d2b5f6ae20496 verde

CI do head 88ab1f8e (check-runs do commit): suíte 1 a 5 de 5, teto de pulados, instalação, bateria (passos, pareceres, verificações longas, python 3.14, espera parecer), catraca e catraca (conferência), todos success. O `gh pr checks` atual já mostra o head seguinte (e03c0d3d, só o parecer de segurança), com a suíte pendente; o do head revisado está completo.

Escopo: `bin/forge-fechar` (FECHAR-RODA-A-COPIA-CONFERIDA, C2 do #983), 7 testes novos em `tests/test_forge_fechar.py`, ajuste em `tests/test_fechar.py`, spec M1 a M4 e duas specs antigas realinhadas. Sem especificação de UX; as obrigações são as da guarda declarada no brief.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| catraca com blob diferente do da develop conferida não roda | AuxiliarConferido.test_catraca_diferente_da_develop_nao_roda | arquivo trocado depois da conferência | passou; falha na base |
| catraca ausente na develop recusa | AuxiliarConferido.test_catraca_ausente_na_develop_nao_roda | caminho ausente (`ausente`, não vazio) | passou; falha na base |
| promover-homolog diferente para o passo 1c | AuxiliarConferido.test_promover_diferente_da_develop_para_o_1c | rc != 0 e mensagem "difere" | passou; falha na base |
| forge-copia diferente não apaga no `--limpar` (rc 3, cópia fica) | LimparComCopiaConferida.test_forge_copia_diferente_da_develop_nao_apaga | cópia preservada | passou; falha na base |
| auxiliares iguais aos da develop rodam | AuxiliarConferido.test_iguais_a_develop_rodam; LimparComCopiaConferida.test_forge_copia_igual_a_develop_apaga | caminho feliz | passou |
| `__file__` real (vizinhos achados) | LimparPeloLink.test_forge_copia_sai_da_arvore_real; AuxiliaresPeloLink.test_catraca_sai_da_arvore_real | execução pelo atalho simbólico | passou |
| FORGE_PROMOVER fora do modo de teste segue recusado e o promover da fábrica vai à develop conferida | test_fechar.Fechar (ajuste, ~linha 332) | cwd com promover diferente do da fábrica | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho ec7f8cf31cddaad0e3835808ef7d8cfba82b7faa --modulos test_forge_fechar`, rc 0:
```
vermelho: base=ec7f8cf31cdd head=88ab1f8e9bb1 módulos=test_forge_fechar (restrito por --modulos)
AuxiliarConferido.test_catraca_ausente_na_develop_nao_roda · H=ok · B=falha · prova (asserção)
AuxiliarConferido.test_catraca_diferente_da_develop_nao_roda · H=ok · B=falha · prova (asserção)
AuxiliarConferido.test_promover_diferente_da_develop_para_o_1c · H=ok · B=falha · prova (asserção)
LimparComCopiaConferida.test_forge_copia_diferente_da_develop_nao_apaga · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=49; prova (asserção)=4
```
Os demais (iguais rodam, igual apaga, ajuste de test_fechar) são regressão do caminho feliz e passam na base por desenho.

## Mutantes
Lista conferida contra o diff: cada linha de guarda mudada tem mutante (compara blob, `esperado` vazio, `ausente`, `promover_teste`). `bin/forge-mutante --processos 2 tests/mutantes/v048-fechar-auxiliar-c2.json`:
```
forge-mutante: pedido=v048-fechar-auxiliar-c2 rev=88ab1f8e9bb1 spec=ec7f7544396fd7f519a5200b5f278f57c71a909236845162cf9ea4a5c2e4d64a
M1 · morreu · bin/forge-fechar:382
M2 · morreu · bin/forge-fechar:397
M3 · morreu · bin/forge-fechar:398
M4 · morreu · bin/forge-fechar:420
```
As specs realinhadas (`v048-fechar-links-auxiliares.json`, M4, e `v047-integracao-em-lote-9.json`, IL-M71) também rodadas: todas morreram, sem sobrevivente.

## Testes dos afetados (local)
`test_forge_fechar` verde no head (H=ok em todos os 53 acima), `tests.test_fechar` 115 testes OK, `tests.test_promover_homolog` 47 testes OK.

## Achados
- A1 (recomendado) bin/forge-fechar:1262 · promover-homolog e forge-copia rodam conferidos, mas ainda usam o disco sem conferência: forge-copia faz `from forge_disco import ...` (bin/forge-copia:45) e chama forge-check; o promover lê forge-check e forge-fechar. Fora do escopo declarado (3 arquivos); vira cartão.
