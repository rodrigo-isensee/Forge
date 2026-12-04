---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-medir-quedas
commit: a606ba9f2f6ccd6ebcda1a27c7559e3ebe812b08
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-03
---
# QA: v048 medir-quedas (E14.1484, E14.1505)

- ci: a606ba9f2f6ccd6ebcda1a27c7559e3ebe812b08 verde

Escopo: hook novo `hooks/medir-maquina.py` (PostToolUse de toda ferramenta), registro em `hooks/hooks.json`, mapa do `bin/forge-testes`, fixtures. Sem especificação de UX; as obrigações são as da decisão do dono de 03/12 (a): anotar a cada 5 min no máximo, sem processo em segundo plano, teto do arquivo, nunca bloquear, achar as quedas (`--quedas`).

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Anota hora, boot, memória e carga, sem saída | test_anota_hora_boot_memoria_do_cgroup_e_carga_sem_saida | modo 0600 | passou |
| Cgroup ausente não falha | test_cgroup_ausente_anota_traco_e_nao_falha | arquivo ausente | passou |
| No máximo a cada 5 min | test_dentro_do_intervalo_nao_anota_e_depois_dele_anota | 300 s | passou |
| Teto: fica a metade mais nova | test_acima_do_teto_fica_a_metade_mais_nova_em_linhas_inteiras | acima de 131072 B | passou |
| Link no lugar do arquivo não é seguido | test_link_no_lugar_do_arquivo_nao_e_seguido | symlink | passou |
| Erro interno sai 0 sem saída (nunca bloqueia) | test_erro_interno_sai_0_sem_saida; fixtures erro-interno e sem-forge-versao | pasta é arquivo | passou |
| --quedas: só lacuna acima de 600 s, nó reiniciado, linha fora do formato, sem arquivo | cinco testes test_quedas_* | 600 s exato, 601 s | passou |
| Boot vem do btime; carga vazia vira traço | test_o_boot_do_no_vem_do_btime_do_proc_stat; test_carga_vazia_anota_traco_e_a_linha_segue_com_seis_campos | /proc vazio | passou |
| Registro em toda ferramenta, uma vez, sem matcher | test_hooks_json_registra_o_hook_em_toda_chamada_de_ferramenta; test_hooks (códigos {0}) | n/a | passou |

## Achados
- A1 (recomendado) hooks/medir-maquina.py:49 · duas chamadas paralelas passam juntas do teste de 5 min e anotam duas linhas, e uma anotação durante o aparar pode se perder. Benigno para medir quedas; só registrado.

## Cenários e resultado real
Vermelho antes do verde, rodado por mim (bin/forge-testes --vermelho 8adc3059d9b567b2d5a501431c07b3edf2786973 --modulos test_hook_medir_maquina):

```
vermelho: base=8adc3059d9b5 head=a606ba9f2f6c módulos=test_hook_medir_maquina (restrito por --modulos)
contagem: prova (API ausente)=1; prova (asserção)=13
```
Os 14 testes caem na base e passam no head; nenhum cai no head.

Mutação: a lista cobre toda condição Python mudada (forge-mutante --cobertura: só hooks/hooks.json fica "não coberto", e não é Python; o teste de registro o guarda). Saída de bin/forge-mutante tests/mutantes/v048-medir-quedas.json tests/mutantes/v048-medir-quedas-2.json: M1 a M18 "morreu", nenhum sobrevivente.

Suíte inteira: não rerrodada; vale o CI do head (todos os checks verdes, fora bateria, bateria (espera parecer) e catraca, que esperam o parecer).
