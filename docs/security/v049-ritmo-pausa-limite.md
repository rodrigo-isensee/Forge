---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-pausa-limite
commit: b860dd3504e8c53ce16a8f957ecbedc79991140e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2207, PR 1490, volta 1)

- ci: b860dd3504e8c53ce16a8f957ecbedc79991140e verde

`gh pr checks 1490` no head b860dd35: todos os jobs concluídos e verdes (suíte 10/10, instalação, mutação das três specs do diff, catraca, pareceres). `tests/test_ritmo.py` local: 46 testes OK.

Gatilhos: leitura de arquivos locais fora do repositório (`~/.claude/projects`), entrada não confiável lida por analisador (linhas JSONL), escrita no quadro por subprocesso.

## Delta lido
`forge-check parecer delta` (e2c12727..b860dd35): no domínio só `bin/forge-ritmo` (`:159` e `:209`, `lstat` e `S_ISREG` antes do `open`); fora do domínio, `tests/test_ritmo.py` (dois testes `test_sessao_fifo_e_ignorada`) e as três specs de `tests/mutantes/`, lidos para conferir a prova.

## Achados anteriores
- A1 (fifo `*.jsonl` trava o `forge ritmo`): resolvido. `bin/forge-ritmo:159` e `:209` pulam o que não é arquivo regular pelo `lstat`; provado pela S1 de novo e pelos dois testes novos.

## Achados
- A1 (recomendado) bin/forge-ritmo:209 · não explorável: só processo do usuário fora do sandbox, correndo a janela lstat-open (`:212`, `:162`), troca a sessão por fifo ou link; ele já para o comando por sinal. Correção: `os.open` com `O_NONBLOCK|O_NOFOLLOW` e `S_ISREG` do `fstat`.

## Sondas
- S1 · mkfifo <casa>/.claude/projects/<pasta do projeto>/f.jsonl; forge ritmo num projeto com .forge/config.json `{}` e com `{"limite_conta": 1000}` (casa trocada) · espera: rc 0, fifo ignorado · obtido: rc 0 nos dois, `não medido` e `30% de 1000`, sem Traceback

## Detalhe
**Outros tipos não regulares (sondas locais, casa temporária, sem rede):** pasta `d.jsonl`, link para `/dev/zero`, link para fifo fora da pasta, fifo em subpasta: rc 0 e a leitura do arquivo regular ao lado mantida, com e sem `limite_conta`. Socket e dispositivo de caractere: o sandbox nega criar (`bind` e `mknod`, EPERM), lacuna de sonda; o `S_ISREG` do `lstat` os exclui pela construção.

**A1 (nova, corrida lstat-open):** sonda em processo que troca o `a.jsonl` por fifo logo após o `lstat` (o `Path.lstat` envolvido, simulando o adversário na janela): `retomada_do_limite` fica presa (5 s sem retorno). O `open` também segue link, então a troca por link para `/dev/zero` daria leitura sem fim de uma linha só. Sem caminho realista: a janela é de microssegundos, o Claude Code não cria fifo nem link ali, o sandbox dos agentes nega escrita em `~/.claude/projects`, e o único ator capaz (processo do mesmo usuário, fora do sandbox, em laço de troca) já mata ou para o `forge ritmo` por sinal, sem ganhar nada a mais. Registrado como recomendado com `não explorável:` (vira cartão, R-SEGURANCA). Correção mínima, nas duas funções: `fd = os.open(caminho, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)`, `st = os.fstat(fd)`, pular se não `S_ISREG` ou mtime velho, e `open(fd, ...)`. Esforço: P. Dono: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas em Python (`python3 -I`), casa temporária, sem rede. Sem varredura de segredos nem SAST: o delta não traz configuração, dependência nem segredo.
