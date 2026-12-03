---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: 2fdbab2cf52e529c12aa4a2b3ac34fdb171465a2
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (PR 1162, espera do pesado pelo relógio)

Escopo: diff `80c46489..2fdbab2c` (hooks/pesado.py, testes e mutantes da espera e das grafias da casca). 1.ª rodada da E1.29.

**Afrouxa: não.** O PR aperta: o prazo pelo relógio (`prazo_s`, hooks/pesado.py:83) faz a recusa do mutante e da suíte dirigida sair pelo hook antes do `timeout` 300 do hooks.json, e mais grafias contam como pesadas. Nenhuma recusa vira aviso; os mutantes M1 e PF-M6 foram reescritos para o código novo, com os mesmos testes.

**Espera e timeout:** o laço mede o prazo em `time.monotonic` (hooks/pesado.py:514-528), `prazo_s` nunca passa de 270 s, e `test_o_espelho_do_timeout_e_o_do_hooks_json` amarra a constante ao hooks.json. No caminho normal (git com limite de tempo, fila sem bloqueio), a recusa sai pelo hook. O que fica sem prazo são os dois flocks bloqueantes (A6).

**Grafias da casca:** a família foi varrida contra o corpus de legítimos do próprio teste (`test_o_legitimo_segue_leve` continua leve, inclusive `bash -- -c` e `bash run.sh -c`). Cinco formas que rodam o texto do `-c` ou o script não pesam (A1 a A5). Todas já faltavam na base, mas o PR promete cobrir as grafias da casca e reescreveu exatamente essa função. Quem chega lá: o agente que leva "tente de novo" (R-TETO) e reescreve o comando, ou que escreve o idioma comum `bash -euo pipefail -c`. O que ele ganha: o mutante ou a suíte dirigida rodam sem a vez, com a máquina carregada.

Gatilhos: hook de controle (hooks/pesado.py, R-TETO), analisador de comando

## Achados
- A1 (bloqueante) hooks/pesado.py:336 · texto_do_c para na primeira palavra que não começa com "-": `bash +o pipefail -c "…"` e `bash +e -c "…"` não pesam, e o "+o" de OPCOES_COM_ARGUMENTO_DA_CASCA (linha 52) é código morto (S1, S2)
- A2 (bloqueante) hooks/pesado.py:341 · uma opção curta junta que termina em opção com argumento (`-eo pipefail`, `-euo pipefail`) pula só 1 palavra, e o nome da opção encerra a busca: o texto do -c não é lido (S3)
- A3 (bloqueante) hooks/pesado.py:358 · texto_do_c recebe as palavras em minúsculas: em `bash -C -c "…"` (noclobber), `-C` vira `-c` e a palavra "-c" é lida como o texto; o ramo do python já usa `originais` (linha 355) (S4)
- A4 (bloqueante) hooks/pesado.py:338 · depois da opção curta com c, o texto é a palavra seguinte, sem pular opções: `bash -c -- "…"` e `bash -c -e "…"` rodam o texto e não pesam (S5, S6)
- A5 (bloqueante) hooks/pesado.py:51 · falta no conjunto `--check-hash-based-pycs`, que leva argumento: `python3 --check-hash-based-pycs default bin/forge-mutante x.json` roda o script e não pesa (S7)
- A6 (recomendado) hooks/pesado.py:24 · o texto diz "nunca pelo runtime", mas os flocks hook.trava e _maquina.trava (linhas 467 e 518) esperam sem prazo; preso além de 300 s, o runtime mata o hook e o comando roda. Diga esse limite ou dê prazo ao flock

## Sondas
- S1 · pesado.pesado('bash +o pipefail -c "bin/forge-mutante tests/mutantes/x.json"', PESADOS_DO_FORGE) · espera: True · obtido: False
- S2 · pesado.pesado('bash +e -c "bin/forge-mutante tests/mutantes/x.json"', PESADOS_DO_FORGE) · espera: True · obtido: False
- S3 · pesado.pesado('bash -euo pipefail -c "bin/forge-mutante tests/mutantes/x.json"', PESADOS_DO_FORGE) e a forma -eo · espera: True · obtido: False
- S4 · pesado.pesado('bash -C -c "bin/forge-mutante tests/mutantes/x.json"', PESADOS_DO_FORGE) · espera: True · obtido: False
- S5 · pesado.pesado('bash -c -- "bin/forge-mutante tests/mutantes/x.json"', PESADOS_DO_FORGE) · espera: True · obtido: False
- S6 · pesado.pesado('bash -c -e "bin/forge-mutante tests/mutantes/x.json"', PESADOS_DO_FORGE) · espera: True · obtido: False
- S7 · pesado.pesado('python3 --check-hash-based-pycs default bin/forge-mutante tests/mutantes/x.json', PESADOS_DO_FORGE) · espera: True · obtido: False

## Detalhe dos achados
As sondas rodaram em processo, pela função `pesado.pesado` do head 2fdbab2c, com PELOS_ARGUMENTOS e PESADOS_DO_FORGE (os dois deram False). Antes, o bash e o python da máquina confirmaram que cada forma de fato roda o texto (`bash <opções> 'echo RODOU'` imprimiu RODOU nas sete).

- **A1 a A4.** Severidade média: o controle de recurso é contornado e não há segredo nem dado em jogo. Correção mínima, toda em `texto_do_c`:
  1. Aceitar como opção a palavra que começa com "-" ou "+", exceto "--".
  2. Ao ler uma curta junta, se a última letra é `o` ou `O`, pular também a palavra seguinte.
  3. Receber as palavras originais, sem baixar a caixa, e só comparar o `c` minúsculo.
  4. Achado o `c`, o texto é a primeira palavra seguinte que não é opção: pular "--" e as opções, inclusive o argumento de `-o`/`+o`/`-O`/`+O`.
  As formas de S1 a S6 entram em `test_casca_com_opcao_junta_ou_longa_pesa`. O corpus de legítimos continua leve. Esforço P. Dono: autor do PR (o hook).
- **A5.** Severidade baixa (grafia rara). Correção mínima: incluir `--check-hash-based-pycs` em OPCOES_COM_ARGUMENTO_DO_PYTHON. O `-Q` não existe no Python 3 e pode sair. Esforço P. Dono: o mesmo.
- **A6.** Severidade baixa: precisa de um processo segurando `.forge/run/.trava` ou `~/.forge/maquina/.trava` por mais de 300 s, seja um hook travado, seja um flock de propósito (o flock abre o arquivo só para leitura, o que o sandbox permite). Esses dois flocks já existiam fora do delta; o texto novo da linha 24 é que promete demais. Correção mínima: trocar "nunca" pelo limite real, ou adquirir os flocks com LOCK_NB e repetir até `fim`, recusando o PELOS_ARGUMENTOS ao vencer. Esforço P. Dono: o mesmo. Cartão à parte, fora do delta: prazo nos flocks também no `principal` (linha 467).

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head 2fdbab2c: todos os checks concluídos com success ou skipped, inclusive a instalação e as 10 partes da suíte. A suíte não rodou nesta máquina (trabalho leve); o mutante não rodou porque o parecer já reprova por defeito provado. Ferramentas: leitura do diff e sondas em processo; gitleaks e semgrep não foram usados (sem segredo nem dependência no delta).
