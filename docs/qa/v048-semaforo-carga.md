---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-carga
commit: 13ab9840e1f353c3b9c465a58b8e449f8c4f7b49
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-11-29
---
# QA: v048 (O7 PR2, admissão do hook pesado por `livre()`)

1ª rodada (E14.324), PR #1005, head 13ab9840 sobre a develop 1bc33680. O afrouxamento de R-TETO (admissão pela carga) é ordem do dono e não está em revisão.

- ci: 13ab9840e1f353c3b9c465a58b8e449f8c4f7b49 verde

CI do head lido nos check-runs do sha: suíte 1 a 5 de 5, bateria (pareceres, passos, verificações longas, python 3.14), instalação, teto de pulados e árvore já provada, todos `success`. Fora a regra: `catraca` (espera o rótulo do dono) e `bateria (espera parecer)`, que esperam parecer.

## Achados
- A1 (bloqueante) hooks/pesado.py:202 · tem_folga lê pesado.json duas vezes (outras_vezes e :202) e indexa vezes[c] em :203; se a vez some entre as leituras, KeyError. motivo() chama fora da trava (teto) e o hook libera sem crítico. Reproduzido; mesmo defeito do parecer de segurança.

## Critério → teste → resultado
Escopo do brief: admissão por `livre()` com piso configurado, 15 s entre admissões, teto de 240 s intacto.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Carga baixa admite com vezes vivas (antes recusava pelas vagas) | `FilaPesada.test_carga_baixa_admite_com_duas_vezes_vivas_que_a_vaga_fixa_recusava` | carga 2,0 em 12 núcleos | passou; vermelho na base |
| Carga no limite (0,75) e memória no piso espera; piso configurado vale | `test_carga_no_limite_ou_memoria_abaixo_do_piso_configurado_espera` | carga = limite, 6 GB vs 8 GB | passou; vermelho na base |
| Intervalo de 15 s entre admissões | `test_admissao_recente_segura_a_seguinte_pelo_intervalo` | 0 s e 16 s | passou; vermelho na base |
| Sem vez viva admite; teto de 240 s segue recusando | `test_bateria_de_outro_projeto_espera_a_vaga_da_maquina`, `test_maquina_cheia_diz_a_pasta_da_maquina_e_os_projetos` | vazio (sem vez) | passou; vermelho na base |
| Vez solta passa à fila que espera | `test_na_espera_a_vaga_solta_passa_por_cima_da_senha_presa` | fila | passou no head; na base dá erro (sem veredito da ferramenta, ver abaixo) |
| Vez forjada com `desde` no futuro não ocupa | `test_vez_com_desde_no_futuro_nao_ocupa` | `desde` futuro | passou |
| Leitura do estado estável durante `tem_folga` (corrida entre projetos) | nenhum | estado muda entre leituras | sem teste: A1 |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho 1bc336800b4f62a03511909c466e87de80d081bf --modulos test_maquina`): `vermelho: base=1bc336800b4f head=13ab9840e1f3 módulos=test_maquina`; revertidos à base: `changelog.d/v048-semaforo-carga.md, hooks/pesado.py`; 5 testes `prova (asserção)`, 32 `não prova (passa na base)` (testes antigos), 1 `sem veredito` (`test_na_espera_a_vaga_solta_passa_por_cima_da_senha_presa`: H=ok, B=erro). Os 5 provam; o sem veredito não conta como prova e não bloqueia.
- Mutantes declarados (`bin/forge-mutante tests/mutantes/v048-semaforo-carga.json`, rev 13ab9840e1f3): M1, M2, M3, M5, M6 · todos `morreu`. A `isenta` (guarda apagada `maquina_cheia`) tem motivo e cruza.
- Cobertura (`--cobertura --base 1bc33680...`): linhas 200, 203, 439 e 483 cobertas (483 e 439 pelas specs v0476 editadas); `isenta · hooks/pesado.py:189(base)`; nenhuma `não coberto`.
- Specs editadas rodadas: `v0476-mp2-mp4-3.json` + `-6.json` (P7 a P10, S1 a S3, M11, N9 a N16) e `v048-semaforo-livre.json` (M1 a M8): todos `morreram` (N9 com `(erro)` sob o mutante e verde sem ele, aceito).
- Sonda do A1 (script do QA em `scratchpad/qa1005-dupla-leitura.py`: `_maquina.ler` devolve uma vez uma vez viva e depois `{}`; chama `pesado.tem_folga`): esperado bool; obtido `KeyError '/p/.forge/run'`. Em `principal` e em `esperar_a_vez` as duas leituras estão sob `_maquina.trava()`; a de `motivo()` (hooks/pesado.py:451, no bloqueio do teto) não.
- Sem teste para o A1: o autor deve cobri-lo (leituras divergentes esperam bool, sem exceção), com mutante sobre a leitura única.
- Acessibilidade e E2E: n/a (hook sem interface).

## Bugs
- Baixa, A1: ver acima; correção do `software-engineer` (autor do PR): ler `pesado.json` uma vez em `tem_folga` e calcular `outras` sobre essa leitura.
