---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-pesado-fila-real
commit: 26ba4d92722860d47b7acc4e49a3ddc3b027382e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v048-pesado-fila-real (PR 1155, E14.1528)

Diff `0ee450e3...26ba4d92` lido inteiro: `hooks/pesado.py`, `bin/forge-pesado`, os testes novos e as specs de mutante. A mudança aperta o controle (ordem do dono de 03/12 ~15:50, E14.1511: "aperta, não afrouxa"). Ela troca o "segue sem a vez" por recusa (exit 2) para o mutante e a suíte dirigida, e não afrouxa nenhuma guarda. CI do head 26ba4d92 verde: suíte 1 a 10, bateria, instalação e catraca. Só `bateria (espera parecer)` ficou pendente, e esse check espera justamente este parecer.

## Gatilhos
Gatilhos: hook de controle (hooks/pesado.py), ferramenta de controle (bin/forge-pesado), classificador de comando (analisador)

## Achados
- A1 (recomendado) hooks/pesado.py:487 · a espera conta 481 voltas de 0,5 s em vez de medir o relógio; cada volta também espera o flock da máquina e lê a carga. Sob contenção, o total passa dos 300 s do timeout em hooks.json:86, o runtime mata o hook e o comando roda sem a vez (a recusa da linha 499 nunca chega).
- A2 (recomendado) hooks/pesado.py:328 · não explorável: o python com opção que leva argumento (`-W ignore`, `-X dev`) e a casca com opção junta ou longa (`bash -ec`, `bash --norc -c`) não pesam (sonda local). Falso negativo de controle cooperativo; o `--rodada` do próprio forge-mutante ainda pede a vez.

## Sondas

## Detalhe dos achados
**A1**: evidência em `hooks/pesado.py:487-497` (`for _ in range(int(espera_s() / PASSO_S) + 1)` com `hook.trava()`, `_maquina.trava()`, `fila_viva` e `tem_folga` em cada volta) e `hooks/hooks.json:86` (`"timeout": 300`). Antes desta mudança, o hook que passava do prazo e seguia dava no mesmo. Agora o desfecho certo é a recusa, e um timeout volta a liberar o comando: o controle falha aberto justo na carga alta, quando a fila importa. Não há atacante; quem é afetado é a disponibilidade da máquina, o que a ordem do dono quer proteger. Severidade baixa. Não provei por sonda (a carga estava acima de 8), por isso o achado é recomendado e não bloqueante. Correção mínima: prazo por `time.monotonic()`, com o laço rodando enquanto `monotonic() < inicio + espera_s()` e uma margem fixa abaixo do timeout do hooks.json (ou um teste que amarre ESPERA_S somado à margem abaixo do timeout). Teste: espera de 1 s com o flock da máquina preso por outro processo deve recusar em menos de 1 s mais a margem. Esforço P. Dono: devops-engineer.

**A2**: sonda local, só leitura, chamando `pesado.pesado(c, PESADOS_DO_FORGE)` direto. Deram falso os comandos `python3 -W ignore bin/forge-mutante x.json`, `python3 -X dev bin/forge-mutante x.json`, `bash -ec "bin/forge-mutante x.json"` e `bash --norc -c "bin/forge-mutante x.json"`. O corpus de legítimos passou sem falso positivo: `python3 bin/forge-mutante --listar`, `forge-testes --afetados`, `cat bin/forge-mutante`, `git log -- bin/forge-mutante`, `echo "bash -c forge-mutante"`, `python3 -m forge-mutante`. As formas do PATH, `env python3`, `timeout`, subshell, `sudo -u`, `exec` e a atribuição de variável pesam. Severidade baixa. Correção mínima, se o dono quiser fechar: pular o argumento de `-W`, `-X` e `-Q` no laço do python e aceitar, na casca, qualquer opção curta que contenha `c` antes do texto. Esforço P. Dono: devops-engineer.

Outros pontos conferidos, sem achado:
- `bin/forge-pesado:66-71`: lê o `pesado.json` da máquina por `_maquina.ler`, que não segue link, não espera FIFO, tem teto de bytes e devolve `{}` fora da forma. `vez_viva` exige dict, pid vivo e `desde` numérico não futuro. O nome do clone e os campos saem por `json.dumps`, que escapa os caracteres de controle, então o texto não mexe no terminal. O arquivo é do mesmo usuário: não há fronteira de confiança cruzada.
- `hooks/pesado.py:498-500`: a recusa só vale no PreToolUse, depois da fila. `vivas` sempre existe, porque o laço roda ao menos uma vez, e a senha presa por flock continua na lista. O evento do `--rodada` usa `.githooks/pre-push --suite`, que não está em PELOS_ARGUMENTOS, então a rodada nunca recusa a si mesma.
- `hooks/pesado.py:529-532`: o rc 3 do `--rodada` no sandbox é ignorado pelos chamadores (`bin/forge-testes:1331` e `bin/forge-mutante:1233` não usam `check`), e a mensagem não traz caminho nem segredo.
- `hooks/pesado.py:332-334`: o `bash -c` recursivo tem índice protegido (`len(palavras) > i + 2`). A profundidade depende do aninhamento de aspas que o próprio agente escreve, sem fronteira de confiança.
- `hooks/pesado.py:391`: o pré-filtro mais largo só manda mais comandos à leitura completa. Isso custa tempo e não abre guarda.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A suíte inteira não rodou aqui: vale o CI do head 26ba4d92, verde. O mutante não rodou: o brief pede carga abaixo de 8, e a máquina estava em 18 a 41 durante a revisão. Faltam no PATH, como lacuna registrada: gitleaks, semgrep, osv-scanner, zizmor e actionlint. A mudança não toca dependência, workflow nem segredo.
