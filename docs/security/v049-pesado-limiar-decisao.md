---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-limiar-decisao
commit: eaf3c3abdf4d65dcbb383b7afba38237f98e6601
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (PR 1266, limiar do hook pesado pela decisão do dono de 05/12, E1.751)

Primeira rodada, no head eaf3c3ab, sobre a base b190a739 (merge-base com a develop). O diff do PR tem 7 arquivos: hooks/pesado.py, que muda 2 linhas, o fragmento de changelog, um teste novo e 4 testes ajustados. O merge 168dcbec só traz a develop e não toca hooks/pesado.py além dessas 2 linhas.

Gatilhos: controle do Forge (semáforo O7 das tarefas pesadas no hook pesado, também lido pelo teto do mutante).

- ci: eaf3c3abdf4d65dcbb383b7afba38237f98e6601 verde (run 47593062811 com headSha eaf3c3ab: suíte 10/10, bateria, instalação e teto de pulados verdes; catraca e catraca (conferência) verdes no run 47593302566; pendente só `bateria (espera parecer)`, à espera deste parecer)

Resumo. O controle mudado aperta e não afrouxa. `FOLGA_GB` sobe de 3.0 para 4.0 (hooks/pesado.py:175), conforme a DECISÃO DO DONO de 2026-12-05 18:26 (opção 1c: 4 GB e a carga como hoje). O commit do hook (4b36ffc9) é do dono, como trecho dele. A fórmula da admissão não muda (hooks/pesado.py:189): continua `carga/nproc < CARGA_MAXIMA` e `memória >= max(piso, FOLGA_GB)`, com `CARGA_MAXIMA` 0.75 inalterada. Os outros caminhos também ficam iguais: o atalho sem vez viva (hooks/pesado.py:182-183) e a recusa quando a medida falha (hooks/pesado.py:187-188). O piso do projeto entra num `max` com a folga. Por isso um `piso_memoria_gb` baixo ou negativo vindo do config do projeto não desce abaixo de 4 GB (S5). O único outro leitor de `FOLGA_GB` é o teto do mutante (bin/forge-mutante:1346), que endurece junto, e o teste dele foi ajustado (tests/test_forge_mutante_teto.py:142). Não há caminho novo de contorno. O efeito colateral é de disponibilidade: as pesadas esperam mais com memória entre 3 e 4 GB. É o que o dono decidiu, e a espera nunca falha.

Os testes ajustados mudam só os números (3 para 4 GB, piso 4 para 5) e mantêm a mesma forma de asserção. Nenhuma asserção caiu, e não entrou `skip`. Dois nomes de teste antigos foram mantidos de propósito por causa da catraca, que está verde no head. Teste afetado rodado no head: `python3 -m unittest tests.test_hook_pesado_limiar_decisao tests.test_pesado_livre` deu `Ran 17 tests ... OK`.

## Sondas
- S1 · `pesado.livre(proc simulado load 1.0 e MemAvailable 3.0 GB, vivas=1, nproc=12)` · espera: False (os 3 GB de antes não bastam) · obtido: False
- S2 · `pesado.livre(proc simulado load 1.0 e MemAvailable 3.99 GB, vivas=1, nproc=12)` · espera: False · obtido: False
- S3 · `pesado.livre(proc simulado load 1.0 e MemAvailable 4.0 GB, vivas=1, nproc=12)` · espera: True (fronteira >= da decisão) · obtido: True
- S4 · `pesado.livre(proc simulado load 1.0 e MemAvailable 4.5 GB, vivas=1, nproc=12, piso=0)` · espera: True, o piso 0 não baixa a folga · obtido: True
- S5 · `pesado.livre(proc simulado load 1.0 e MemAvailable 3.9 GB, vivas=1, nproc=12, piso=-9)` · espera: False (piso negativo do projeto não contorna a folga de 4 GB) · obtido: False
- S6 · `pesado.livre(pasta /proc vazia, vivas=1, nproc=12)` · espera: False (medida que falha espera) · obtido: False
- S7 · `pesado.livre(proc simulado load 9.0 e MemAvailable 18 GB, vivas=1, nproc=12)` · espera: False (carga 0,75 como hoje) · obtido: False

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: leitura do diff, o teste novo e um teste afetado rodados no head, sondas locais com /proc simulado em pasta temporária (FORGE_CGROUP vazio) e leitura do CI. Não houve varredura externa. gitleaks, semgrep e zizmor não se aplicam, porque o diff não toca segredo, workflow nem dependência.
