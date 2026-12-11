---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-vez-na-pasta-da-rodada
commit: 897c8a5a34588187b6e76cf0c39b2d818366852e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (MUTANTE-VEZ-NA-PASTA-DA-RODADA, PR 1394, PR-2b do semáforo, E1.1525)

Gatilhos: controle do Forge (o pedido da vez ao semáforo de carga do `bin/forge-mutante`, O7-SEMAFORO-PESADO).

- ci: 897c8a5a34588187b6e76cf0c39b2d818366852e verde
- CI do head 897c8a5a (check-runs do commit): suíte 10/10, instalação de ponta a ponta, bateria (pareceres, passos, verificações longas, suíte verde), catraca e conferência, teto de pulados, árvore já provada; nada vermelho nem pendente. É também a prova de que as falhas de `test_forge_mutante` vistas no sandbox não vêm deste PR.
- rodado aqui: `tests.test_mutante_vez_na_pasta` no head revisado, 6 testes, OK, sem `skip` nem `expectedFailure` no arquivo. Suíte inteira e mutação não (mutação fora do sandbox pelo Controlador: 2 de 2 morreram).
- afrouxa: não. Nenhuma asserção removida; o `sub/` saiu do `setUp` para o único teste que o usa.

## O que mudou e por que não abre caminho
- Só o `cwd` do subprocesso muda (`bin/forge-mutante:1757`): o executável segue sendo o `hooks/pesado.py` da raiz do plugin (`Path(__file__)` resolvido), com `-s -E`, sem stdin; o A1 segue guardado (`tests/test_mutante_vez_na_pasta.py:124`). Com script por caminho, o `sys.path[0]` é a pasta do hook, não o cwd: o projeto não injeta módulo.
- A pasta vem de `Path.cwd()` depois do `chdir` ao toplevel do git (`bin/forge-mutante:1869`, `:1917`), nunca de argumento ou ambiente; A2 provado em `tests/test_mutante_vez_na_pasta.py:95`.
- Com `--rodada`, o hook monta o evento pelo `os.getcwd()` (`hooks/pesado.py:573`) e não consulta os `pesados` do projeto (`hooks/pesado.py:476`). O que o projeto controla no cwd (`.forge/config.json` com `hooks_desligados`, `.forge/run/`) é o mesmo que o hook já lê e grava no PreToolUse de todo comando no projeto; o dono do projeto só pode desligar a própria vez, sem ganho de privilégio. O `forge-mutante` já roda os testes do projeto, confiança maior que a do registro.
- O teto sem a vez e o hook continuam da raiz do plugin (`tests/test_mutante_vez_na_pasta.py:133`, `:149`); o ponta a ponta com o hook real prova a vez em `projeto/.forge/run/pesado.json`, nada em `plugin/.forge/run` e nenhum `erros.log` (`:105`, A5: o hook carrega o `bin/forge-check` do plugin).

## Mutantes e prefixos
- SP-M3 e SP-M5 (`tests/mutantes/v049-mutante-vez-na-pasta-da-rodada.json`): o `de` de cada um aparece uma vez só no head e nenhuma na base.
- Todo `de` das specs em `tests/mutantes/` que miram o `bin/forge-mutante` conta igual na base 34899e71 e no head, incluídos SR-M2 (`v048-semaforo-agentes.json`, o prefixo `recusa = esperar_a_vez(Path(__file__)` segue único) e M1, M2, M7 de cada spec.
- O MAPA de `bin/forge-testes` só ganha `test_mutante_vez_na_pasta` no grupo FORGE_CHECK (o ponta a ponta carrega o `bin/forge-check`).

## Rede, segredo e importação
Sem rede, segredo, dependência nem workflow no diff. O fragmento de changelog é texto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas de varredura de segredo, SAST e de workflow ausentes do PATH (lacuna registrada; o diff não toca workflow nem dependência). Revisão estática do diff `34899e71..897c8a5a` e leitura de `hooks/pesado.py` (`--rodada`, `principal`) e `hooks/_comum.py` (`projeto`, `config`, `run`).
