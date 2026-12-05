---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-teto-sem-vez
commit: 2b4b6117d1b6682d047b6195375067943c241d4a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (MUTANTE-TETO-SEM-VEZ, PR 1208, E1.369)

Gatilhos: controle do Forge (o semáforo de carga do `bin/forge-mutante`, O7-SEMAFORO-PESADO).

- ci: run 47488992117 no head 7af20d3d (o Revisar-sha 2b4b6117 mais os pareceres de review e QA, só `docs/`) verde: suíte 10/10, instalação de ponta a ponta, bateria, catraca conferência, teto de pulados; só `bateria (espera parecer)` aguarda este parecer.
- rodado aqui: o teste novo de abuso `tests.test_forge_mutante_teto` (5 testes, OK, /proc simulado) e duas sondas fora da árvore (abaixo). Suíte inteira e mutação ficam no CI.
- afrouxa: não. O teto só aperta.

## O teto só aperta (caminho a caminho, antes × depois)
- vez concedida (rc 0): segue nos dois (`bin/forge-mutante:1286`); nenhum caminho novo pula a vez.
- `FORGE_ENTRADA=push`, hook ausente ou symlink: segue nos dois (`bin/forge-mutante:1279`), intocado.
- rc diferente de 0 (o 3 do sandbox): antes seguia mudo; agora mede e recusa acima do teto (`:1286`, `:1308`, saída 2 em `:1393-1396`).
- prazo vencido, `OSError` ou `ValueError` ao chamar: antes seguia; agora mede e recusa acima do teto (`:1285`).
- sem medida (hook sem os módulos, /proc ilegível, núcleos indefinidos): segue com aviso (`:1305`), o mesmo resultado de antes, agora dito. Exceção fora da lista do `except` derruba o processo antes da rodada (fecha, não abre).
- mutantes M1 a M7 de `tests/mutantes/v049-mutante-teto-sem-vez.json` cobrem o rc ignorado, o prazo, a medida, cada lado do teto e a recusa; o SR-M2 do v048 segue amarrando o pedido da vez.

## "Sem medida segue com aviso" não abre jeito de forçar a rodada
- Por arquivo: a medida lê só `FORGE_PROC` ou `/proc` e o cgroup (`hooks/agentes.py:164-169`); a raiz dos hooks vem do próprio `__file__` resolvido, não do repositório-alvo nem do cwd. Nenhum arquivo do projeto entra na decisão.
- Por ambiente: `FORGE_PROC`, `FORGE_NPROC` e `FORGE_CGROUP` (substitutos de teste) podem mostrar folga ou tirar a medida; quem controla o ambiente já pulava o semáforo inteiro com `FORGE_ENTRADA=push`, e antes deste PR todo rc diferente de 0 seguia. Nenhum poder novo.
- Sonda: `FORGE_SEMAFORO_ESPERA_S` = `0`, `nan`, `-1`, `inf` com load1 40 em 4 núcleos: rc 2 nos quatro (recusa). `FORGE_NPROC=x`: rc 0 com "sem medida da máquina" (o caso acima, só por ambiente).

## Rede, segredo e importação
- Sem rede nova: o diff não abre conexão nem chama serviço; a medida é leitura local.
- Sem segredo na saída: o aviso traz load, núcleos, GB livres e o `repr` do erro de medida (no máximo um caminho local).
- A importação em processo de `hooks/agentes.py` e `hooks/pesado.py` (`bin/forge-mutante:1294`, com `sys.path.pop` no `finally`) é código da mesma árvore do executável, mesma confiança que a chamada em subprocesso; os dois têm guarda de `__main__` e não rodam ao importar. Efeito colateral: o `aperto_da_cpu` pode gravar `cpu-anterior.json` na pasta da máquina, como qualquer hook (erro de gravação engolido). Sem caminho de ataque.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas de varredura de segredo, SAST e de workflow ausentes do PATH (lacuna registrada; o diff não toca workflow nem dependência). Revisão estática do diff `a21f9235..2b4b6117` e leitura de `hooks/agentes.py` (medir, nucleos) e `hooks/pesado.py` (--rodada).
