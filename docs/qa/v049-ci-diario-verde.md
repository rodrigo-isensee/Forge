---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-ci-diario-verde
commit: 0db9e675d27e723499e352cd03266b41075fcb3c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-ci-diario-verde (E1.2852)

- ci: 0db9e675d27e723499e352cd03266b41075fcb3c verde

`gh pr checks 1593` no head: suíte 1/10 a 10/10, instalação, teto de pulados, catraca (conferência) e as duas mutações do diff (`v049-diario-mutantes-matriz` e `v0481-f6-ci-uma-vez`) concluídas e verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.

afrouxamento real: não. Os testes mudados trocam 3 por 4 (matriz, mensagem de recusa, conjunto aceito, `PARTE` 5 recusada) sem remover asserção; o caso do dia 6 passou de `[1, 1, 1]` para as cargas ordenadas `[0, 1, 1, 1]`, equivalente com a quarta parte vazia; as specs de mutantes só acompanham o texto novo, e o `de`/`para` mais curto de dois mutantes continua casando uma vez.

## Critério → teste → resultado
Escopo do diff contra a `develop` (base 573b5309): `.github/workflows/diario.yml`, 3 módulos de teste, 2 specs de mutantes e o changelog.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Matriz de 4 partes, nome `parte N/4`, timeout 60 | `test_matriz_de_tres_partes_dentro_do_timeout` | 4 partes, 60 min | passou (cai na base) |
| Partes disjuntas, a união é a fatia do dia, nos 30 dias do ciclo | `test_partes_disjuntas_cobrem_a_fatia_do_dia_de_30_dias` | dia 6: 3 specs, 4ª parte vazia | passou (cai na base) |
| Pesos desiguais não juntam as specs pesadas | `test_pesos_desiguais_nao_juntam_as_specs_pesadas_numa_parte` | cargas 40, 40, 30, 30 | passou (cai na base) |
| `PARTE` ausente ou fora de 1 a 4 sai 1 | `test_parte_ausente_ou_fora_de_1_a_4_e_recusada_com_saida_1` | 0, 5, -1, vazio, " 1" | passou (cai na base) |
| Mutante vivo reprova só o job e a matriz não cancela as partes | `test_exit_um_com_mutante_vivo`, `test_f6_diario_mutante_vivo_reprova_o_job_e_so_ele` | `fail-fast: false` | passou (já passava na base; guarda o que não mudou) |
| `--ids` só com pendente conhecido, sob a variável nova `filtrada` | `test_f6_diario_roda_uma_spec_por_chamada_sem_os_pendentes_conhecidos` | spec com pendente | passou |
| Matriz do prazo por spec segue `[1, 2, 3, 4]` | `test_timeout_do_job_e_matriz_ficam` | matriz | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_diario_mutantes_matriz tests.test_diario_mutantes_prazo tests.test_suite_partes.FiacaoDoCI`: 33 testes, OK.
- Vermelho (`bin/forge-testes --vermelho origin/develop --modulos tests.test_diario_mutantes_matriz`): `vermelho: base=573b5309bf60 head=0db9e675d27e módulos=test_diario_mutantes_matriz`; revertidos à base `.github/workflows/diario.yml` e o changelog; 4 provam por asserção (matriz, recusa de `PARTE`, partes disjuntas, pesos desiguais); 1 não prova (`test_exit_um_com_mutante_vivo`, passa na base: guarda a falha com mutante vivo, comportamento que não mudou).
- Mutação: `bin/forge-mutante` não rodou aqui (o semáforo da máquina recusou no sandbox, saída 3, carga 1.00 acima do teto 0.75; nada foi executado, então não vale como prova minha). Vale o CI do head: os checks `mutação (specs do diff)` das duas specs passaram. Conferi à mão as 13 linhas da spec nova contra o diff do workflow: a matriz, o timeout, `PARTE` (conjunto, recusa, saída 1), `leve == parte`, `cargas[leve] += len(ids)`, a ordem por peso e `cargas.index(min(cargas))` têm mutante; `filtrada` tem o da spec `v0481-f6-ci-uma-vez`.
- Simulação de merge: a base do head é a própria `origin/develop` (573b5309), sem divergência.
- Janela de carga: `cpu.pressure` não existe no cgroup (PSI desligado); `cpu.stat` no início usage_usec 23012338082 e no fim 23028871371, sem linhas de throttle lidas.

## Achados
- A1 (recomendado) .github/workflows/diario.yml:137 · o desempate por nome (`s[0]`) da ordem por peso e o `sorted(minhas)` da linha 142 não têm mutante nem teste com ordem observável; declarar mutante (ou equivalente com justificativa). Sem efeito na cobertura da fatia, só na estabilidade da divisão.
