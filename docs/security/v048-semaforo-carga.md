---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-carga
commit: 13ab9840e1f353c3b9c465a58b8e449f8c4f7b49
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (O7 PR2, admissão do pesado por livre())

1ª rodada (E14.325), PR #1005, head 13ab9840 sobre a develop 1bc33680. Diff lido inteiro: `hooks/pesado.py` (+30/-13), `tests/test_maquina.py`, os mutantes (`v048-semaforo-carga.json`, `v048-semaforo-livre.json`, `v0476-mp2-mp4-*.json`) e o fragmento do changelog. O afrouxamento de R-TETO (admissão pela carga) é ordem do dono e não está em revisão.

## Gatilhos
Gatilhos: hook (controle do Forge: `hooks/pesado.py`, semáforo de tarefa pesada, R-TETO).

## Achados
- A1 (bloqueante) hooks/pesado.py:202 · tem_folga lê pesado.json duas vezes (outras_vezes e de novo aqui); entre as leituras a chave some e vezes[c] dá KeyError. motivo() a chama fora da trava no teto (:489); a exceção cai no executar, que libera sem crítico: a tarefa roda após 240 s.

## Sondas
- S1 · `python3 -I -c` em `hooks/`: `_maquina.ler` devolve `{'/p/.forge/run': {pid vivo, desde agora}}` na 1ª leitura e `{}` na 2ª (a vez solta pelo PostToolUse de outro projeto entre elas); `pesado.tem_folga(None,'u',time.time())` · espera: bool (recusa segue) · obtido: `KeyError '/p/.forge/run'`

## Detalhe dos achados
**A1.** Antes, `maquina_cheia` lia o estado uma vez só (`len(outras_vezes(...)) >= vagas()`). Agora `tem_folga` (`hooks/pesado.py:197-206`) chama `outras_vezes` (1ª leitura de `~/.forge/maquina/pesado.json`) e depois relê o arquivo (`:202`) e indexa `vezes[c]` (`:203`). Em `principal` e no laço de `esperar_a_vez` as duas leituras ficam sob `_maquina.trava()`, sem corrida. Mas `motivo` (`:451`) roda dentro do f-string do `bloquear` do teto (`:489`), já fora do `with`: um PostToolUse de outro projeto, que grava com a trava (`marcar_na_maquina(hook, None)`), pode tirar a vez entre as duas leituras. O resultado é `KeyError`, que vai ao `except Exception` de `executar` (`hooks/_comum.py:2991`); `falhar_fechado` só bloqueia com `critico`, e o `pesado` não tem crítico. Por isso o hook sai com 0 e **libera** a tarefa que devia recusar no teto. Caminho: nenhum atacante (os arquivos de estado são negados ao Bash, `hooks/doutor.py:339`); é corrida benigna entre projetos. A probabilidade é baixa e o efeito é uma suíte pesada fora da trava de memória. É regressão deste PR contra "o teto de 240 s não muda". Severidade baixa, defeito provado (S1), esforço P.
Correção mínima (dono: autor do PR, `software-engineer`): uma leitura só em `tem_folga`, por exemplo `vezes = _maquina.ler("pesado.json")` primeiro e `outras` calculada sobre ela, ou `vezes.get(c, {})`/`isinstance(..., dict)` em `:203`. Teste: o da S1 (leituras divergentes) espera um booleano, sem exceção.

O que foi conferido sem achado, na pergunta do brief (forçar admissão ou travar os outros):
- **/proc forjado:** a medida vem de `agentes.medir` (`hooks/agentes.py:108-123`) sobre `FORGE_PROC` ou `/proc`, e `nproc` de `FORGE_NPROC`. Os dois estão no ambiente do processo do hook, que o Bash do agente não define (a `env` do `settings.json` é protegida). Medida inválida com vez viva não admite (`hooks/pesado.py:178-179`). Nada de novo aqui em relação ao PR1.
- **`FORGE_PESADO_INTERVALO_S`** (`hooks/pesado.py:188-193`): também vem só do ambiente do hook. Valor inválido volta a 15 e negativo vira 0. O 0 só tira o intervalo: a carga e a memória continuam valendo.
- **Piso forjado:** `agentes.piso_de_memoria` (`hooks/agentes.py:126-132`) aceita só número positivo; booleano, texto, zero, negativo e NaN voltam a 2 GB. O piso vem da config **do próprio projeto** (`hook.config()`, `hooks/pesado.py:206`). Piso alto (até `Infinity`) só faz esse projeto esperar e recusar no teto. Piso baixo cai a no mínimo `FOLGA_GB` (4 GB) livres. Um projeto não muda a admissão de outro.
- **Vez forjada para travar os outros:** `outras_vezes` só conta vez viva (`vez_viva`, `hooks/pesado.py:227-230`: pid e início vivos, `desde` numérico e não futuro), e o teste `test_vez_com_desde_no_futuro_nao_ocupa` cobre o caso sob carga alta. O intervalo usa o mesmo `desde` já validado. O estado da máquina é negado ao Bash.
- **Testes:** `tests.test_maquina.FilaPesada` passa localmente (`Ran 13 tests ... OK`). Eles cobrem a carga baixa que admite, a carga no limite, o piso configurado e o intervalo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, execução local da classe de teste e a sonda S1. Não usei varredura externa.
- ci: 13ab9840e1f353c3b9c465a58b8e449f8c4f7b49 verde
