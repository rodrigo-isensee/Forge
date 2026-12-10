---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-apoio-cpu-periodo-zero
commit: ee6f1eb75938270fea83745790317577d31a0c3b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.842, PR 1296, E1.838)

- ci: ee6f1eb75938270fea83745790317577d31a0c3b verde

Run 47877466223 (headSha ee6f1eb7, conclusion success): suíte 10/10, bateria (passos, python 3.14, verificações longas, suíte verde), instalação, teto de pulados, catraca (conferência) e árvore já provada verdes; pendente só `bateria (espera parecer)`, que espera este parecer.

## Escopo conferido
- `bin/forge_apoio_testes.py:40-44`: `limites_do_cgroup` converte os dois campos de `cpu.max` para inteiro e recusa cota ou período menor ou igual a zero com `ValueError`, capturado; os núcleos ficam `None`. Antes, período 0 levantava `ZeroDivisionError`, fora do `except`, e derrubava a leitura inteira. Um campo só cai no desempacotamento (`ValueError`), também capturado.
- `bin/forge-testes:243`: o MAPA leva `test_apoio_testes_cgroup` quando o diff toca `forge_apoio_testes.py`; `tests/test_testes_tocados.py:787` afirma a entrada.
- Fragmento `changelog.d/v049-apoio-cpu-periodo-zero.md` presente; mutantes em `tests/mutantes/v049-apoio-cpu-periodo-zero.json`, um por condição da guarda da linha 41.
- Tamanho: 7 linhas de código (H1), um comportamento.

## Julgamento: cair nos núcleos do nó
É o lado seguro. `None` aqui tem o mesmo sentido de `max` (sem limite de CPU no cgroup), já tratado pelo chamador: `scripts/suite-paralela.py:245` faz `min(nos, cpus or nos)`, então o resultado nunca passa dos núcleos do nó. O número de processos continua limitado pela memória (`livre` e `teto`, lidos à parte em `limites_do_cgroup`, e `numero_de_processos`), e o semáforo da máquina segue pela carga (`load1/nproc`), que não depende de `cpu.max`. O kernel recusa período 0 e cota 0 na escrita do cgroup v2; esses valores só chegam por arquivo forjado (`FORGE_CGROUP`) ou pelo `-1` do v1, em que tratar como "sem limite" é a leitura correta. Cair em 1 núcleo seria mais conservador, mas inventaria um limite que o arquivo não declara; a troca de crash por "sem limite" é o comportamento que o docstring já prometia para os outros casos.

## Provas locais (só o que o diff toca)
- `python3 -m unittest tests.test_apoio_testes_cgroup`: 8 testes, OK.
- `python3 -m unittest tests.test_testes_tocados.PlanoAfetados`: 9 testes, OK.
- Mutantes da guarda `bin/forge_apoio_testes.py:41`, aplicados à mão numa cópia (o `forge-mutante` recusou pela carga da máquina, load1/nproc 1.00 no teto 0.75): guarda desligada (`if False:`), período `< 0` e cota `< 0`, os três mortos pelos testes declarados no JSON.
- `bin/forge-mutante --cobertura --base 399f3d81`: `coberta · bin/forge_apoio_testes.py:41`, pelos três mutantes do arquivo do pedido.

## Sondas

## Parecer
Aprovado no head ee6f1eb7. A correção é mínima, troca o crash por "sem limite" que o chamador já sabe tratar, os testes cobrem período 0, negativo, cota 0, cota -1, `max`, vazio, um campo e ausência do arquivo, e cada condição da guarda tem mutante morto. Nota sem cartão: o `IndexError` do `except` da linha 44 ficou inalcançável com o desempacotamento, inofensivo.
