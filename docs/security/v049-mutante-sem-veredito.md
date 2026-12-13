---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-sem-veredito
commit: 5af33ef4b98b4584485ccb150e6e59a8bbf013e7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (E1.1301, PR 1380, rodada do forge-mutante parada pelo sinal)

Escopo: `git diff e8136320..5af33ef4` (bin/forge-mutante, a spec nova tests/mutantes/v049-mutante-sem-veredito.json, o acerto da spec lote-unico-032-l33, o teste novo e o fragmento do changelog). CI do head: run 48531298014, `headSha` 5af33ef4, verde (suíte 1/10 a 10/10, instalação, catraca e bateria), fora `bateria (espera parecer)`, que espera este parecer; o módulo tests/test_forge_mutante.py rodou na parte 6/10 sem falha nem pulo (o teste novo, com SIGTERM e SIGHUP, e o `test_sigterm_no_meio_mata_todos_os_processos_e_apaga_as_copias`).

## Gatilhos
Gatilhos: controle do Forge (a prova de mutação que o `forge-check entrega --mutantes` aceita, `bin/forge-mutante --log`; tratamento de sinal e limpeza das cópias em $TMPDIR).

## Achados

## Sondas

## Detalhe dos achados
Os três ataques do brief, cada um com a sonda, rodada na cópia de revisão no head 5af33ef4 (módulo de sonda fora do repositório, `python3 -I`, carregando bin/forge-check e bin/forge-mutante). A rodada de ponta a ponta da CLI não roda neste sandbox: o semáforo recusa (`load1/nproc 1.00 no teto 0.75`, a medida do aperto do cgroup), e a recusa não foi contornada; a ponta a ponta é a do CI acima.

- **Ataque 1: o log fechado pelo sinal passar como prova de mutação aprovada.** `bin/forge-mutante:1278-1286` grava `rc=<128+sinal>` (o padrão 2 para outra exceção); o único leitor do log é `motivo_da_prova` (`bin/forge-check:4356`), que exige `rc=0` na última linha. O sinal só sai por `sair_pelo_sinal` (`bin/forge-mutante:301-302`, sempre 128 + n) e não há outro `sys.exit` no caminho da rodada (só o de `main`, linha 1790): nenhum caminho do sinal grava `rc=0`. Sonda S1: o log no formato que o teste novo exige no CI (head, branch, a linha `pedido= rev= spec=` certa, o motivo `sem veredito` e `rc=129` ou `rc=143`) dado ao `motivo_da_prova` com a spec do diff: obtido "a última linha não é rc=0" nos dois. Barrado.
- **Ataque 2: a limpeza no SIGHUP apagar fora do TMPDIR ou seguir link.** A pasta é a do `tempfile.mkdtemp` (`bin/forge-mutante:1415`, 0700 e nome aleatório dentro do TMPDIR) e a limpeza é `shutil.rmtree(..., ignore_errors=True)` (`bin/forge-mutante:1454`), que na versão da stack em uso não segue link (`rmtree.avoids_symlink_attacks` verdadeiro). Sonda S2: pasta `forge-mutante-*` com link para uma pasta de fora e link para um arquivo-canário dentro da cópia, e a própria pasta trocada por um link; obtido: canário vivo nos dois casos e a pasta de trabalho apagada. Barrado.
- **Ataque 3: o sinal deixar processo filho rodando.** O SIGHUP agora cai no mesmo `except BaseException` que chama `encerrar_todos` (`bin/forge-mutante:1430-1433`: SIGKILL no grupo de cada teste em curso, sob a trava em que `rodar`, linhas 318-325, confere o `ABORTAR` antes de subir outro); antes deste PR o SIGHUP matava o pai pelo padrão e deixava os testes, em sessão própria, órfãos. Sonda S3: um processo em sessão própria com um neto que grava um pulso a cada 0,1 s, posto em `ATIVOS`, e `encerrar_todos()`; obtido: filho morto por SIGKILL (rc -9), o pulso do neto parou, e `rodar` depois disso devolve None sem subir processo. Barrado.

Recomendação não bloqueante (não explorável: quem manda o sinal é o próprio ambiente do agente, não um atacante, e o que sobra é uma pasta vazia ou a espera dos testes até o prazo, sem prova falsa nem processo órfão): os tratadores entram em `bin/forge-mutante:1414` antes do `mkdtemp` (1415) e do `pool.submit` (1422), fora do `try` interno; um sinal nessa janela de microssegundos sai sem a mensagem `sem veredito`, deixa a pasta vazia do `mkdtemp` (sinal antes do `try` externo) ou espera os mutantes já enviados ao pool rodarem (sinal no meio do `submit`). Correção mínima, se o dono quiser: criar a pasta e instalar os tratadores já dentro do `try` externo (o `finally` restaura só os instalados) e enviar ao pool dentro do `try` interno · esforço P · dono: tech-lead. Fica em prosa, fora do bloco de achados, como cartão opcional.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `grep` dos leitores do log (só o `forge-check entrega --mutantes`), as sondas S1 a S3 e o CI do head. Varredura de segredos e de dependências não se aplica (o diff não toca configuração, dependência nem workflow). Lacuna: a rodada de ponta a ponta da CLI não roda no sandbox (semáforo), coberta pelo CI.
