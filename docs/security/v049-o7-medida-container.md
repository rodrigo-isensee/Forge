---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-o7-medida-container
commit: 68ba8c417f14035191dbc13be9c8652e2667eec7
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1195, O7 medida do container, E1.285)

Escopo: diff `7a1469ee..68ba8c41` (hooks/agentes.py, hooks/pesado.py, specs de mutante, testes). Gatilhos: controle do Forge (hook de semáforo `R-TETO`), specs de mutante de guarda.

Resumo. A metade de memória resiste aos ataques do brief: memory.max `max`, ilegível, não numérico, negativo ou memory.current ausente caem no /proc ou recusam (sondas abaixo, todas `livre False`). A folga de 3 GB no total segue a ordem do dono de 04/12 16:03; o piso do projeto maior que 3 GB continua valendo (tests/test_pesado_livre.py). M3 e M10 da spec v048-piso-pelo-cgroup saíram junto com o código que guardavam (`min(memoria, livre)` e `if livre is not None and memoria is not None` não existem mais em hooks/ nem bin/); M8 foi reescrita com contexto único e a M3 da v048-semaforo-livre guarda a expressão nova. Nenhum invariante de tests/config.json nem regra com ID muda. O bloqueio é a metade de CPU: o aperto de cpu.stat não funciona entre processos de hook e some em silêncio sem `nr_throttled`.

## Achados
- A1 (bloqueante) hooks/agentes.py:142 · o aperto só compara com a leitura anterior do mesmo processo (_THROTTLED); cada hook pesado é um processo novo, então a 1ª checagem (pesado.py:487) dá carga 0 e admite com o container estrangulado; sem cpu.stat ou nr_throttled, idem e sem aviso (S1, S2)
- A2 (recomendado) hooks/agentes.py:1545 · FORGE_CGROUP agora substitui a medida real (antes só podia apertar, pelo min com o nó) e não entra na lista de escapes registrados junto de FORGE_NPROC e FORGE_PROC

## Sondas
- S1 · cgroup simulado (memory.max 12 GB, current 1 GB, cpu.max 2 núcleos), cpu.stat nr_throttled 5 num processo e 90 no seguinte, cada um `agentes.medir()` e `pesado.livre(vivas=1,nproc=2)` · espera: 2º processo carga 2.0, livre False · obtido: (0.0, 11.0, 12.0) livre True
- S2 · o mesmo cgroup sem o arquivo cpu.stat, `agentes.medir()` e `pesado.livre(vivas=1,nproc=2)` · espera: aviso de uma linha ou recusa · obtido: (0.0, 11.0, 12.0) livre True, nenhum aviso

## Detalhe dos achados
**A1.** Evidência: hooks/agentes.py:128 (`_THROTTLED`, "uma por processo"), :142 (sem leitura anterior, `None`), :155 (`None` vira carga 0.0); hooks/pesado.py:487 chama `tem_folga` → `livre` → `medir` uma vez no processo do hook antes de qualquer espera, e só o laço de `esperar_a_vez` (:529) relê no mesmo processo. Caminho: com outra vez pesada viva e memória acima da folga, um comando pesado chega ao hook; o primeiro `livre` nunca vê aperto e admite, mesmo com nr_throttled subindo (o container local tem `nr_throttled 87`, ou seja, o caso é real). Com o controlador de CPU não delegado (cpu.stat sem `nr_throttled`) a metade de CPU some de vez, sem o aviso que o E1.272 pede para medida ausente. Não há atacante externo: o dano é disponibilidade (o pesado admitido sobre o container estrangulado, o que a O7 existe para impedir). Severidade: média. Correção mínima: (a) guardar o `nr_throttled` anterior e a hora entre processos no diretório da máquina (`_maquina.gravar`, um arquivo pequeno, valor velho além de alguns segundos tratado como sem leitura) ou, sem leitura anterior válida, amostrar cpu.stat duas vezes com ~250 ms entre elas (só roda com outra vez viva); (b) sem `nr_throttled` legível com memória do cgroup legível, aviso de uma linha (o mesmo `_AVISADO`) e a carga como não medida, nunca 0. Teste: dois processos (ou `_THROTTLED` limpo entre chamadas, simulando processo novo) com nr_throttled subindo dão `livre False`; cpu.stat ausente dá o aviso. Esforço: P. Dono: devops-engineer (autor do E1.272).

**A2.** Evidência: hooks/agentes.py:1545-1547 registra só FORGE_NPROC e FORGE_PROC; bin/forge_apoio_testes.py:16 e hooks/agentes.py:138 leem FORGE_CGROUP também com /proc real. Caminho: só quem controla o ambiente da sessão do Claude Code (o dono); um agente não muda o ambiente do hook. Antes, FORGE_CGROUP só podia reduzir a memória (min com o nó); agora a troca afrouxa a medida sem rastro. Severidade: baixa. Correção mínima: incluir "FORGE_CGROUP" na tupla da linha 1545. Junto, se barato: em bin/forge_apoio_testes.py:27, memory.current negativo ou menor que inactive_file vira `None` (hoje dá livre maior que o teto; o núcleo não produz esse valor, só a variável). Esforço: P. Dono: devops-engineer.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Testes rodados aqui, um módulo por vez (ordem do dono de 04/12): tests.test_agentes_medida_cgroup, tests.test_pesado_livre, tests.test_piso_cgroup, todos OK. Suíte e mutação não rodadas aqui (só no CI); o estado do CI do PR não foi conferido nesta sessão (sem acesso ao gh), o que não muda o parecer reprovado. Sondas por leitura de cgroup simulado em diretório temporário, sem tocar o sistema.
