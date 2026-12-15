---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-conformidade-atualizar-help
commit: 2637561e06ea17f4f0a1692af5ac1c6b5489837d
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2391, PR 1534, código da E1.2381)

## Gatilhos
Gatilhos: hook de conformidade (guarda de comando do agente), R-CONFORMIDADE.

## Achados
- A1 (bloqueante) hooks/conformidade.py:4262 · a ajuda liberada atrás do xargs troca de sentido: `xargs -I --help forge atualizar --help` (e `-I-h`, `-i--help`, `--replace=--help`) põe a entrada no lugar do `--help` e roda `forge atualizar --sim` ou `forge-voltar-versao --ja-confirmado`; o hook dá rc 0 (S1, S2; base rc 2).

## Sondas
- S1 · echo --sim | xargs -I --help forge atualizar --help · espera: rc 2 (R-CONFORMIDADE), como na base e2259c84 · obtido: rc 0; com eco no lugar do forge, o xargs executa `forge atualizar --sim`
- S2 · echo --ja-confirmado | xargs -I -h forge-voltar-versao -h · espera: rc 2 (R-CONFORMIDADE), como na base e2259c84 · obtido: rc 0; com eco no lugar do binário, o xargs executa `forge-voltar-versao --ja-confirmado`

## Detalhe dos achados
**A1** · evidência: `hooks/conformidade.py:4262` decide por `so_ajuda_da_atualizacao(palavras)`, e `palavras` é o comando já desembrulhado dos lançadores (`leitura_do_segmento`, chamada em `hooks/conformidade.py:2976`); a tabela do xargs em `hooks/_comum.py:2151` consome `-I <valor>` como opção, então a sequência `forge atualizar --help` chega à função idêntica à forma direta. O xargs com `-I`/`-i`/`--replace` substitui o texto de troca pela linha da entrada padrão: o argv real não é o que o hook leu. O comentário da linha diz que "com envolvedor (env, nohup), a recusa segue", e não segue (o review também viu isso em `env` e `nohup`, inofensivos; o xargs não é).
Caminho de ataque: o agente, no projeto, roda numa linha só a S1 e o hook deixa passar `forge atualizar --sim` (ou a volta de versão já confirmada, S2), justamente a ação que a R-CONFORMIDADE reserva à pessoa no terminal. A segunda camada (`recusar_dentro_do_claude` em `bin/forge_versoes.py:574`) ainda recusa dentro da sessão, mas a própria docstring dela a chama de "dissuasão, não fronteira".
Severidade: média (guarda contornada, segunda camada de pé; há caminhos anteriores ao PR para o mesmo fim, nos cartões abaixo, que não abonam um caminho novo aberto pelo próprio diff).
Correção mínima: liberar a ajuda só quando o comando foi escrito sem lançador, como o comentário promete: em `leitura_do_segmento`, passar a `atualizacao` se `originais[:1] == palavras[:1]` (ou, no mínimo, `not atras_do_xargs(escritas, palavras)`, que já existe em `hooks/conformidade.py:1563`) e só fazer o `continue` da ajuda nesse caso. Teste: S1, S2 e as variantes `xargs -I-h forge-voltar-versao -h`, `xargs -i--help forge atualizar --help` e `xargs --replace=--help forge atualizar --help` em `ATUALIZACAO_AINDA_RECUSADA`, com mutante na condição nova. Esforço: P. Dono: quem implementou a E1.2381.

### Conferido sem defeito (o resto do pedido da etapa)
Rodei o hook do head e o da base (`e2259c84`) no mesmo projeto descartável, com cerca de 110 entradas. Passam só no head e só imprimem a ajuda: forma direta com aspas, redirecionamento, subshell e chaves, comentário depois (`--help #; forge atualizar`), `bash -c` e `eval` com só a ajuda, `env`/`nohup`/`sudo`/`timeout`/`time`/`exec`/`command` (argv igual), xargs sem `-I` (anexa argumentos depois do `--help`, e os dois binários tratam `-h`/`--help` em qualquer posição antes de agir: `bin/forge-atualizar:296`, `bin/forge-voltar-versao:93`; o despachante `bin/forge` só faz `exec`), variável de ambiente e outro caminho do binário (o agente já rodava script próprio com outro nome na base). Seguem recusados: encadeamento com `;`, `&&`, `||`, `|`, `|&`, `&`, quebra de linha, `if ... then`, substituição `$(...)`, crase, `<(...)` e `>(...)` com a atualização dentro, heredoc com a atualização, argumento extra (`--help --sim`, `--sim --help`, `--help=1`, `-h -h`, `-- --help`, `--help --`, `{--help,--sim}`, `--help{,}`, `$'--help'`, glob, variável), `voltar-versao` com versão ou `--ja-confirmado`, `forge -h atualizar`, `forge sugerir -h`, `forge-sugerir -h`, busybox. `forge atualizar --help` com `\r` no fim passa no hook, mas o binário recebe `--help\r` e sai com "opção desconhecida" antes de agir: não explorável.

### Cartões fora do delta (já passavam na base e2259c84, não são deste PR)
- `coproc forge atualizar` e `coproc forge-voltar-versao`: rc 0 na base e no head; o hook não trata `coproc` como lançador. Dono: quem mantém `hooks/conformidade.py`.
- `parallel forge atualizar ::: x` e `echo atualizar | xargs -I X forge X`: rc 0 na base; lançador fora da tabela e subcomando vindo da entrada.
- `alias up='forge atualizar --sim #'` e script próprio executável com a atualização dentro: rc 0 na base; interpretador com `-c` e a chamada dentro de texto do programa também.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, execução local do hook do head e da base sobre entradas escritas à mão (sem executar o atualizar). Varreduras de segredo e de dependência não se aplicam ao diff (só código do hook, teste, mutantes e changelog).

- ci: 2637561e06ea17f4f0a1692af5ac1c6b5489837d verde
Checks do Revisar-sha concluídos e verdes (10 partes da suíte, instalação, mutação das specs do diff, bateria longa e passos), fora `catraca`, `catraca (conferência)` e `bateria (pareceres)`, que esperam parecer ou rótulo.
