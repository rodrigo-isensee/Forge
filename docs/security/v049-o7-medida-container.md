---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-o7-medida-container
commit: 5a4bdb8b261f717d4a28f25ccef991965aeef9b3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1195, O7 medida do container, E1.285), revalidação

Delta lido: `forge-check parecer delta` de 68ba8c41..5a4bdb8b; no domínio, hooks/agentes.py e tests/test_agentes_medida_cgroup.py (as specs de mutante -2 e -3 lidas como guarda). Rodada anterior (reprovado em 68ba8c41) no git, commit bf0ca04. Gatilhos: controle do Forge (semáforo `R-TETO`), specs de mutante de guarda.

Resumo. A1 e A2 resolvidos. O aperto de CPU agora tem base entre processos (arquivo `cpu-anterior.json` na pasta da máquina, válido por 60 s) e, sem base, a razão nr_throttled/nr_periods; cpu.stat ausente ou forjado dá carga `None` com aviso, e `livre` recusa (espera com prazo, não libera). FORGE_CGROUP só aperta (mínimo com o MemAvailable de /proc) e é registrado como escape. Nenhum invariante nem regra com ID muda no delta.

## Estado dos achados anteriores
- A1 (bloqueante): resolvido. hooks/agentes.py:151 lê a base gravada (tipos conferidos, 0 <= idade < 60 s); :160 razão sem base; :180 `None` com aviso de uma linha. Sondas S1 e S2 refeitas em processos separados: passam (abaixo). Teste: tests/test_agentes_medida_cgroup.py (processo novo simulado por `_THROTTLED.clear()`), 18 OK.
- A2 (recomendado): resolvido. hooks/agentes.py:177 min com MemAvailable sob FORGE_CGROUP; :1575 FORGE_CGROUP na lista de escapes. O complemento opcional (memory.current negativo em bin/forge_apoio_testes.py) perde o caminho: só chega pela variável, agora limitada pelo /proc e registrada.

Observação sem achado: a base em `~/.forge/maquina/cpu-anterior.json` pode ser forjada (nr alto) por quem escreve na pasta da máquina e silencia o aperto por até 60 s; é a mesma fronteira de `pesado.json`, que já dá o mesmo poder, e a pasta é 0700 do usuário (`_maquina.pasta`, sem link). Não abre caminho novo.

## Sondas
- S1 · cgroup simulado (memory.max 12 GB, current 1 GB, cpu.max 2 núcleos), nr_throttled 5 num processo `python3 -c pesado.livre(vivas=1,nproc=2)` e 90 no processo seguinte · espera: 2º processo False · obtido: 1º True, 2º False, 3º (sem subir) True
- S2 · o mesmo cgroup sem cpu.stat · espera: aviso ou recusa · obtido: aviso "sem nr_throttled legível…", (None, 11.0, 12.0), livre False
- S3 · base gravada com t=1 (velha) e razão 95/1000 · espera: base ignorada, razão abaixo de 0,5 · obtido: livre True (correto: sem aperto medido)
- S4 · cpu.stat `nr_throttled x` · espera: não medido · obtido: aviso, livre False
- S5 · FORGE_CGROUP com 11 GB livres e MemAvailable 1 GB · espera: 1 GB · obtido: (0.0, 1.0, 12.0)


## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado aqui só o módulo afetado (ordem do dono de 04/12): tests.test_agentes_medida_cgroup, 18 OK. Suíte e mutação só no CI do PR, conferido no head 5a4bdb8b (`gh pr checks 1195`).
