---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-medir-quedas
commit: a606ba9f2f6ccd6ebcda1a27c7559e3ebe812b08
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048 (E14.1507), hook medir-maquina para achar cada queda do container, PR 1148

1.ª rodada de review do PR 1148 no head a606ba9f (classe com controle: hook novo e `hooks/hooks.json`). Lido o diff inteiro desde a base 8adc3059: `hooks/medir-maquina.py`, `hooks/hooks.json`, `bin/forge-testes`, `tests/test_hook_medir_maquina.py`, `tests/test_hooks.py`, os 3 fixtures, as duas specs de mutantes, o fragmento do changelog e os derivados (`docs/hooks-fixtures.md`, `docs/indice-forge.md`).

- ci: a606ba9f2f6ccd6ebcda1a27c7559e3ebe812b08 verde
- `gh pr checks 1148` no head: suíte 1/10 a 10/10, instalação (python 3.14), passos, verificações longas, catraca (conferência), teto de pulados e árvore já provada verdes; pendente só `bateria (espera parecer)`, que espera os pareceres.
- testes do item: `python3 -m unittest tests.test_hook_medir_maquina` na cópia do head: 14 testes, OK (0,29 s).
- mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v048-medir-quedas.json tests/mutantes/v048-medir-quedas-2.json`: M1 a M18 morreram (rev a606ba9f2f6c).
- cobertura das guardas: `bin/forge-mutante --cobertura --base 8adc3059`: as 12 linhas de guarda de `hooks/medir-maquina.py` cobertas; `hooks/hooks.json` aparece como não coberto, mas é registro em JSON sem guarda, e a catraca (conferência) passou no CI.
- tamanho (H1): cerca de 121 linhas de código (101 do hook, 16 do `hooks.json`, 4 do `bin/forge-testes`), um comportamento; dentro do teto.
- escopo: faz o que a decisão do dono de 03/12 (a) pede (hora, memória do cgroup e carga, sem processo em segundo plano, no máximo a cada 5 min, arquivo em `~/.forge-contrib`, que sobrevive à recriação); nada além do `--quedas` para ler as lacunas.
- custo por chamada de ferramenta: cerca de 28 ms medidos (`time python3 -s -E hooks/medir-maquina.py`), dentro do esperado para um PostToolUse sem matcher.
- segurança e QA revisam em paralelo; valem os pareceres deles, não refeitos aqui.

## Achados
- A1 (recomendado) hooks/medir-maquina.py:49 · mtime no futuro (relógio voltou, arquivo tocado adiante) para a anotação até o relógio alcançá-lo: arquivo com `touch -d '+2 days'` e o hook rodado ficou com 1 linha. Sugestão: anotar também quando `agora - st_mtime < 0`.
- A2 (recomendado) hooks/medir-maquina.py:67 · O hook morto pelo timeout de 10 s entre o `os.open` do tmp e o `os.replace` deixa `medidas-maquina.tsv.<pid>.tmp` para sempre ao lado do arquivo; nada o apaga. Sugestão: apagar o tmp no `finally` do aparo.

## Sondas

## Parecer
Aprovado. O hook é pequeno, só biblioteca padrão, nunca escreve na saída e sai 0 em qualquer erro (o `except Exception` do `__main__` é a guarda certa para um hook que só mede; M5 prova). A escrita se defende do que importa no caminho fixo: `O_NOFOLLOW` contra link (M4), `O_NONBLOCK` contra FIFO sem leitor, arquivo `0o600` (M10) e pasta `0o700`. O aparo troca o arquivo de uma vez (`os.replace`), guarda a metade mais nova em linhas inteiras (M2, M3), e a concorrência entre duas chamadas no máximo duplica ou perde uma amostra, o que não estraga a medida. O `--quedas` ignora linha fora do formato (M8, M9) e marca o reinício do nó pelo `btime` (M7, M12).

Os testes rodam o hook de verdade em subprocesso com ambiente limpo e o mesmo `python3 -s -E` do `hooks.json`, e cada guarda tem o ramo de falha testado por comportamento (nenhum lê o texto da fonte). A troca da regex `HOOK` em `bin/forge-testes` (hífen no nome) e a linha do mapa fazem o plano dirigido achar o teste novo; o `test_hooks` passa a tratar o medir-maquina como hook que nunca bloqueia, coerente com o código.

A1 e A2 são bordas raras sem prejuízo à medida e não bloqueiam (`R-REVIEW`); viram cartão nas ideias depois do merge.
