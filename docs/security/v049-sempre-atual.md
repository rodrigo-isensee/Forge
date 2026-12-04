---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-sempre-atual
commit: 47da753e14b9c1d18ded57711f710548a133b480
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049-sempre-atual (PR 1186, E1.238)

Escopo: diff `ad87d623..47da753e` (só `tests/test_sempre_atual.py` e o fragmento do changelog). Nenhum código de produção mudou; `bin/forge_versoes.py` (guarda `dentro_do_claude`) está igual à develop.

## Gatilhos
Gatilhos: teste de controle de segurança (guarda `dentro_do_claude`, D30b).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

- **A guarda não afrouxou.** `tests/test_sempre_atual.py:1135` (`AncestralDaMaquina`) dubla `_pai_e_nome` com `(2, "claude")` e, fora da rodada, com o ambiente limpo (`clear=True`, sem `CLAUDECODE`), exige `motivo_dentro_do_claude() == "claude"` (linha 1142): prova o caminho do ancestral em `bin/forge_versoes.py:545-550` (a subida começa em `/proc/self`, anda com pid > 1). Se o dublê ou a subida quebrasse, o retorno seria `""` ou `bwrap` e o teste cai. A linha 1144 prova a recusa pela variável do Claude Code pelo `fsa.main` (rc 2). `Entrada` (linhas 933-939) segue provando que `main` recusa com rc 2 sem criar `Rodada`, e `ModuloComoScript` (1361) o mesmo pelo bloco `__main__`.
- **A dublagem não esconde o caso fora do Claude.** O dublê `(0, "")` de `EmProcesso.rodar` (linha 1127) não é novo neste PR, vale só dentro de `rodar` e é restaurado ao `(2, "claude")` antes da asserção da 1142; o ambiente continua contando dentro dele (1144). O caminho `bwrap` não é tocado aqui e segue coberto pelos testes do PR 1185.
- **`ProcFalsoComPidPequeno`** (168-175) dubla `os.getpid` só para a leitura de `/proc` falso (`processos_de_interesse`), que não passa pela guarda; os pids fictícios acima do pid do teste (126) não mudam o que as asserções provam (claude, fechar, dúvida).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head 47da753e verde (todas as partes da suíte, instalação, catraca; só `bateria (espera parecer)` pendente, à espera dos pareceres). Teste local não rodado: carga da máquina acima de 8 (loadavg 64) durante toda a revisão. Revisão estática por leitura; nenhuma ferramenta de varredura necessária para um diff só de testes.
