---
tipo: revisao-devops
contrato: 1
pedido: v048
branch: melhoria/v048-medir-quedas
commit: a606ba9f2f6ccd6ebcda1a27c7559e3ebe812b08
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-03
---
# Review de devops: v048 (medir-quedas, PR 1148, E14.1514)

Escopo: gatilhos da classe C (`bin/forge-testes`, `hooks/hooks.json`, `hooks/medir-maquina.py`). Nada em `.github/`, `Dockerfile*`, `compose*` ou IaC.

- ci: a606ba9f2f6ccd6ebcda1a27c7559e3ebe812b08 verde

## Resultado
Aprovado, sem achado bloqueante.

- Custo (`R-CUSTO`): o hook só lê `/proc` e `/sys/fs/cgroup` e grava uma linha a cada 5 min; sem rede, sem serviço, sem processo em segundo plano.
- Execução: `python3 -s -E` com `timeout: 10`, igual aos hooks vizinhos; `exit 0` sempre e erro engolido, então não bloqueia chamada de ferramenta (`R-VERIFY` intacta).
- Arquivo em `~/.forge-contrib` (sobrevive à recriação do container), modo 0600, `O_NOFOLLOW` e `O_NONBLOCK`; teto de 128 KiB com poda atômica por `os.replace`.
- `bin/forge-testes`: o mapa passa a rodar `test_hook_medir_maquina` para o hook e para o `hooks.json`; a regex `HOOK` aceita hífen, necessário para o nome `medir-maquina`.
- `hooks.json` continua JSON válido (4 grupos em PostToolUse) e a descrição cita o hook.
- CI: o Revisar-sha a606ba9f e o head atual 7733e979 têm CI verde; o delta entre eles é só `docs/reviews/`, `docs/qa/`, `docs/security/`.
- `actionlint` e `zizmor` ausentes nesta estação; sem workflow no diff, não pesa.
