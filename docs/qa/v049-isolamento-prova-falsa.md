---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-isolamento-prova-falsa
commit: 8a41134db97fda2d823c385f73c4a22dc7d79c8e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 (E1.583, PR 1260, ISOLAMENTO-PROVA-VERDE-FALSO)

Diff `d2dd4dd2..8a41134d` lido: `scripts/preparar-estacao.sh` (`provar_isolamento`), `tests/test_preparar_estacao.py`, a spec `tests/mutantes/v049-isolamento-prova-falsa.json`, o ajuste do M11 da spec v048 e o fragmento de changelog.

## Critério → teste → resultado
| Critério (E1.575) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| FORGE_MONTAGENS vinda do ambiente é recusada, com a causa e o conserto | `CaminhosDoIsolamento.test_forge_montagens_vinda_de_fora_e_recusada_com_a_causa` | variável definida de fora (arquivo forjado); rc 1; sem "isolamento: ok" | passou |
| Pasta já montada fora, sem montagem do isolamento por cima, reprova dizendo a causa | `test_pasta_ja_montada_fora_que_o_isolamento_nao_cobre_reprova_com_a_causa` | contagem dentro igual à de fora | passou |
| Pasta já montada fora, com o isolamento montando por cima, passa (sem condenar para sempre) | `test_pasta_ja_montada_fora_que_o_isolamento_cobre_passa` | contagem dentro maior que a de fora | passou |
| Abertura de contagem que falha reprova com a mensagem dela | `test_abertura_de_contagem_que_falha_reprova_com_a_causa_dela` | bwrap recusando na 1ª abertura (rc 1) | passou |
| Verde falso antigo segue barrado (pastas vazias, isolamento desligado, conteúdo aparecendo) | testes existentes de `CaminhosDoIsolamento` (M11 da spec v048 reapontado para o novo trecho) | contagem 0 de fora e de dentro | passou |

## Verificação
- ci: 8a41134db97fda2d823c385f73c4a22dc7d79c8e verde
- `gh pr checks 1260`: run 47551560849 no head `8a41134d`; tudo pass (bateria pareceres, passos, python 3.14, verificações longas, suíte 1 a 10 de 10, catraca, conferência, teto de pulados, instalação). Pendente só `bateria (espera parecer)`, por desenho; os `skipping` são jobs de push na develop.
- Vermelho (`bin/forge-testes --vermelho d2dd4dd2aa753376e541534133faf54992af75fc --modulos tests.test_preparar_estacao`, `base=d2dd4dd2aa75 head=8a41134db97f`, saída 0): três provam (`H=ok · B=falha · prova (asserção)`): `test_forge_montagens_vinda_de_fora_e_recusada_com_a_causa`, `test_pasta_ja_montada_fora_que_o_isolamento_nao_cobre_reprova_com_a_causa`, `test_abertura_de_contagem_que_falha_reprova_com_a_causa_dela`. O teste "cobre passa" é controle positivo e passa na base, por desenho; 27 testes antigos seguem verdes no head.
- Cobertura das linhas mudadas (guardas do shell, conferidas à mão porque `forge-mutante --cobertura` marca `.sh` só como "não coberto"): guarda de FORGE_MONTAGENS (M1), `[ "$rc" = 0 ]` da 1ª abertura (M4), comparação `-gt "$3"` (M2) e ramo `ja-montado` (M3): toda linha de guarda tem mutante e teste que a pega. Linha descoberta: só o valor padrão `:-x` (A1).
- Bordas lidas: variável definida e vazia também recusa (`+x`); caminho com espaço sai escapado (`\040`) na contagem; contagem ausente vira `x` e cai em `nao-escondido`.
- Mutantes: não rodados aqui (ordem do dono; a mutação é do CI). Suíte inteira não rodada aqui; vale o CI do head.

## Achados
- A1 (recomendado) scripts/preparar-estacao.sh:565 · o padrão `${contagens[i]:-x}` (contagem ausente cai em `nao-escondido`) não tem mutante nem teste; trocar `x` por `0` não derruba nada. Vira cartão depois do merge.
