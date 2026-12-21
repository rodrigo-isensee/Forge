---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-unico-pr1
commit: 6c7ff2d1b9d2fa519711e58660de35e159d31715
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049-semaforo-unico-pr1

PR 1608 (E1.3017, cartão SEMAFORO-UNICO-PARA-QUALQUER-SUITE, PR-1 de `docs/kanban/desenho-semaforo-unico.md`), diff `5c7addc93d..6c7ff2d1b`.

## Gatilhos
Gatilhos: código de controle da fábrica em `bin/` (semáforo de carga e memória da máquina pedido pelo `forge-mutante`), specs de mutante das guardas do semáforo.

## Veredito: sem afrouxamento real
Refatoração equivalente, ramo a ramo, ao `esperar_a_vez` antigo de `bin/forge-mutante` (base, linhas 1845-1862):
- dispensa (envio `FORGE_ENTRADA=push`, hook ausente, hook link simbólico): mesma condição literal em `bin/forge_semaforo.py:34`; antes `None`, agora `Vez("dispensada")`, que `pedir_a_vez` (`bin/forge-mutante:1855`) devolve como `None`. Igual.
- vez pega: rc 0 (`SAIDA_VEZ = 0`, `bin/forge_semaforo.py:16` e `:42`) devolve `None`. Igual.
- sem a vez: qualquer outro rc, `OSError`, `ValueError` (espera inválida) ou prazo vencido viram `sem_vez` (`bin/forge_semaforo.py:41-42`) e o `forge-mutante` mede a máquina por `teto_sem_vez(raiz, ...)` (`bin/forge-mutante:1857`), com a mesma frase de causa de antes. Igual; continua falhando para o lado seguro.
- origem do hook e do interpretador: o hook segue vindo só do plugin (`Path(plugin)`, `bin/forge_semaforo.py:33`; o chamador passa `Path(__file__).resolve().parent.parent`), nunca da pasta da rodada; `-s -E` mantido com o motivo (AR-5 conferido: o hook importa módulos da pasta dele; sem `-I`, o `sys.path[0]` é a pasta do hook do plugin, não o cwd); `cwd=pasta` mantido.
- carga do módulo novo: pelo arquivo irmão do script (`bin/forge-mutante:175-177`), como o `forge_apoio_testes`; sem busca no `sys.path` nem no cwd. Módulo ausente ou quebrado derruba o `forge-mutante` antes de qualquer rodada (fecha, não abre).
- specs de mutante: reapontadas para o arquivo novo com o mesmo número de entradas e o mesmo texto de guarda (AR-12 conferido); 5 mutantes novos em `tests/mutantes/v049-semaforo-unico-pr1.json` cobrem a dispensa (cada operando), a espera inválida e a política do chamador. A isenta da guarda `r.returncode == 0` em `bin/forge-mutante` não isenta código vivo: a guarda saiu do arquivo e a nova (`bin/forge_semaforo.py:42`) é coberta pela spec `tests/mutantes/v049-mutante-teto-sem-vez.json`.
- nenhuma lista de proteção, regra, hook ou workflow foi tocado; `hooks/pesado.py` e `bin/forge-testes` (fora o MAPA, que só acrescenta testes) ficam como estavam.

Provas: CI do head `6c7ff2d1b9d2fa519711e58660de35e159d31715` verde (run 50586358981, success: suíte 10/10, catraca, teto de pulados, mutação das 5 specs do diff); local, `python3 -m unittest tests.test_forge_semaforo tests.test_semaforo_carga tests.test_forge_mutante_teto tests.test_mutante_vez_na_pasta`: 30 testes, OK (inclui C1 exclusão e C2 vivacidade com o hook real, sem pulo).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Informativa, sem caminho de ataque: a isenta da spec nova só vale enquanto um diff edita essa spec; se um PR futuro a editar e reintroduzir `r.returncode == 0` no `bin/forge-mutante`, a catraca não pediria mutante para esse trecho. O review do PR futuro vê a linha; não vira cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura estática do diff e execução local dos testes novos e dos que copiam o módulo. Faltam no ambiente (lacuna, sem instalação): varredor de segredos, SAST e linters de workflow; o diff não traz segredo nem workflow, e o passo de segredo roda no CI.
