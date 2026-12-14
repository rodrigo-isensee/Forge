---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-erros-aviso-bytes-reais
commit: f7a0c4480c453b534e23ad85300705b478d65ea5
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 erros-aviso-bytes-reais (E1.2078, PR 1470), volta 1

- ci: f7a0c4480c453b534e23ad85300705b478d65ea5 verde

Revalidação do delta 858b1d66..f7a0c448 (`forge-check parecer delta`: revalida sim, o último parecer era reprovado). Delta de código: `bin/forge_erros.py` ganha `ler_bytes` (um descritor só, devolve os bytes); `ler` vira o decode dele; `erros_dos_pedidos` mede `len(dados)` dos bytes lidos, sem 2.º stat pelo caminho. Mais 5 testes em `AvisoDeTamanho`, specs de mutantes M2 a M4 e de/para alinhados (v048-forge-erros, v049-erros-aviso-tamanho, v051). Sem contrato nem UI (acessibilidade e E2E: n/a). O remoto avançou depois para 6e057aa2 só com o parecer de segurança (sem código); o `commit:` é o do código testado.

Achados da 1.ª rodada: A1 (bloqueante) resolvido: a medida vem do mesmo descritor, e a janela apagado/link/regravado tem teste (provas abaixo). A2 (recomendado) atendido: testes da janela, do vazio e do ausente na abertura.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O aviso diz o tamanho do arquivo, não o do texto recodificado | `test_bytes_invalidos_avisam_o_tamanho_real_do_arquivo` | 900.001 bytes inválidos | passou (a base falha: prova por asserção) |
| A medida não falha com o arquivo apagado depois da leitura (A1) | `test_pedido_apagado_depois_de_ler_nao_levanta` | janela leitura→medida | passou; M2 o mata |
| Link ou regravação depois da leitura não muda o aviso | `test_pedido_trocado_por_link_depois_de_ler_nao_avisa`, `test_pedido_regravado_maior_depois_de_ler_nao_avisa` | 10 bytes lidos contra 950.000 / 1.500.000 no disco | passou; M2 os mata |
| Pedido vazio não avisa nem vira motivo | `test_pedido_vazio_nao_avisa_nem_vira_motivo` | 0 bytes | passou |
| Pedido ausente na abertura vira motivo "ilegível", sem exceção | `test_pedido_ausente_na_abertura_vira_motivo_sem_aviso` | ausência entre glob e abertura | passou; M3 o mata |
| Limiar de 90% exclusivo, aviso no meio da faixa e no teto, recusa acima do teto, pedido pequeno sem aviso | `test_limiar_de_90_por_cento_e_exclusivo`, `test_950_mil_bytes_avisa_e_ainda_le`, `test_no_teto_avisa`, `test_acima_do_teto_recusa_e_manda_arquivar`, `test_pedido_pequeno_nao_avisa` | 900.000 / 900.001 / 1.000.001 / 100 | passou |

## Provas à mão
- A suíte inteira é a do CI do mesmo sha (abaixo). Local: `python3 -m unittest tests.test_forge_erros` (cache de bytecode desligado): 70 testes, OK.
- Vermelho (`bin/forge-testes --vermelho baadf75e --modulos test_forge_erros`, saída 0): `vermelho: base=baadf75e466d head=f7a0c4480c45 módulos=test_forge_erros (restrito por --modulos)`; `contagem: não prova (passa na base)=64; prova (API ausente)=5; prova (asserção)=1`. O teste do cartão prova por asserção (`H=ok · B=falha`); os 4 novos da janela e do ausente provam só que a API (`ler_bytes`) não existia na base, e a prova de comportamento deles é o M2 e o M3 abaixo, que os matam.
- Mutantes (`bin/forge-mutante`, rodou, `exit=0`): `v049-erros-aviso-bytes-reais.json` M1 morreu (linha 83), M2 morreu (83), M3 morreu (79, erro), M4 morreu (47, erro); `v049-erros-aviso-tamanho.json` M1 morreu (83), M2 (22), M3 (80); `v048-forge-erros.json` M1 a M8 mortos; `v048-forge-erros-2.json` M9 a M16 mortos; `v051.json` M1 a M3 mortos. Nenhum sobrevivente. "(erro)" é teste que dá erro sob o mutante e passa sem ele (mata, pela regra da ferramenta).
- Cobertura (`bin/forge-mutante --cobertura --base baadf75e`, `base=baadf75e466d14adf125f0ef15cb0382c3fb2afc mb=baadf75e466d14adf125f0ef15cb0382c3fb2afc rev=f7a0c4480c453b534e23ad85300705b478d65ea5`): linhas 47, 79 e 83 cobertas e provadas acima; as três specs editadas têm o `de` achado no arquivo (a ferramenta os aplicou).
- Janela de carga: início `load1/nproc 0.00` (a própria ferramenta, teto 0.75, 13,4 GB livres); fim 0.00 e 13,6 GB; `cpu.pressure` ausente no cgroup, `cpu.stat` `throttled_usec 8824262249` (acumulado do cgroup, sem salto atribuível à rodada, que durou segundos). Não é teste de velocidade.
- CI do head f7a0c448 (check-runs do commit, `gh pr checks 1470`): `bateria (pareceres)`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `catraca (conferência)`, `catraca`, `instalação (python 3.14)`, `teto de pulados (python 3.12)`, as 10 partes de `suíte (python 3.12)` e `bateria (suíte verde, falta parecer)` em success; só `bateria (espera parecer)` pendente (espera este parecer). Sem rerrodar o SHA.

## Parecer
Aprovado: o A1 está corrigido na raiz (medida pelos bytes do mesmo descritor), com teste e o mutante M2 que o guarda, e nenhum achado novo no delta.
