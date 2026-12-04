---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-medir-quedas
commit: a606ba9f2f6ccd6ebcda1a27c7559e3ebe812b08
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048 (medir-quedas, PR 1148)

E14.1509, 1.ª rodada, diff `8adc3059..a606ba9f` (hook novo `hooks/medir-maquina.py`, registro em `hooks/hooks.json`, mapa do `bin/forge-testes`, fixtures e testes).

## Gatilhos
Gatilhos: hook novo (roda fora do sandbox a cada chamada de ferramenta), hooks/hooks.json.

## Achados

## Sondas

## Detalhe dos achados
Sem achado bloqueante nem recomendado. O que foi conferido:

- **Nunca bloqueia nem fala:** `hooks/medir-maquina.py:92-101` engole toda exceção e sai 0 sem escrever na saída; registro em `hooks/hooks.json:137-149` sem matcher, `timeout: 10`, com `-s -E` igual aos outros 29 registros. Teste: `tests/hooks/medir-maquina/erro-interno.json` e `tests/test_hooks.py:1539` (código só 0).
- **Escrita fora do sandbox num caminho que o agente alcança** (`~/.forge-contrib`, gravável no sandbox): `hooks/medir-maquina.py:56` abre com `O_NOFOLLOW|O_NONBLOCK|O_APPEND`, `0o600`; o temporário do corte (`:67-71`) usa `O_EXCL|O_NOFOLLOW` e troca por `os.replace`. Link simbólico no lugar do arquivo: recusado (sonda local, alvo intacto; teste `tests/test_hook_medir_maquina.py:85`). FIFO sem leitor: `O_NONBLOCK` falha e a exceção é engolida.
- **Link físico no lugar do arquivo** (o `O_APPEND` seguiria o inode): sem caminho realista. Os arquivos protegidos do sandbox são montagens próprias (`link` dá EXDEV), tudo o que está na montagem de `~/.forge-contrib` o agente já escreve, e o conteúdo anexado não é controlado por ele (hora, boot, valores do cgroup e da carga).
- **Conteúdo:** `linha()` (`:36-41`) troca tab e quebra de linha de cada campo; leituras com teto (`:21-26`, 4 KiB; `/proc/stat` 64 KiB); o arquivo tem teto de 128 KiB com corte para a metade (`:51-52`; sonda: 200 000 bytes viraram 65 624, modo 600). Sem dado pessoal nem segredo: só memória, carga e boot do nó.
- **Variáveis `FORGE_MEDIDAS`/`FORGE_CGROUP`:** vêm do ambiente do processo do Claude Code, que o agente não define para o hook; quem as controla já controla o hook.
- **`--quedas`** imprime campos do arquivo sem filtrar caractere de controle; é uso manual do dono no terminal, sem entrada de terceiro, fica como nota, não achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Teste novo rodado local: `tests.test_hook_medir_maquina`, 14 testes OK. Suíte inteira: CI do PR 1148 no head `a606ba9f` verde (suíte 10/10, bateria, instalação, catraca; `gh pr checks 1148` rc=0). Ferramenta faltando no PATH: o varredor de segredos e o SAST (lacuna; o diff foi lido à mão, sem segredo).
