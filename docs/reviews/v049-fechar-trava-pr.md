---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-trava-pr
commit: d0200514d008aa7aa5cc13f0b3ffd08f4b2aa364
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049, PR 1176 (trava por PR no forge-fechar), E1.184

## Achados
- A1 (recomendado) bin/forge-fechar:2059 · corrida de 3 sessões na liberação: se C cria a trava entre o `mv` de B e a volta por `ln`, a volta falha, B apaga a morta (que é a trava de A) e A e C seguem juntas. Precisa de trava morta e 3 sessões no mesmo instante; registrar no PR como risco ou recusar a volta sem o `ln`.
- A2 (recomendado) bin/forge-fechar:2049 · a chave é origin mais branch, não o número do PR: uma branch de mesmo nome reaberta em até 24 h depois do merge para com 4 e manda ao `--limpar`. Raro no fluxo (branch apagada no passo 7), mas a mensagem podia citar o caso e o `rm`.
- A3 (recomendado) bin/forge-fechar:2053 · o ramo `*)` (estado desconhecido com pid e data válidos) não tem teste nem mutante; os casos de `test_trava_ilegivel_para` param todos na regex da linha 2034. Um caso `xyz 1 - <ns> <agora> 9` fecharia o ramo.
- A4 (recomendado) tests/test_fechar_trava_pr.py:100 · M14 e M15 morrem por erro (`FileNotFoundError` no `read_text`), não por asserção; um `assertTrue(self.trava().exists())` antes deixa a morte legível. O mesmo na linha 174.

## Parecer
Aprovado. 1.ª rodada, instância diferente do autor; diff `a9fa23d7...d0200514`: 2 commits, 5 arquivos, `bin/forge-fechar` com +80/-1 contando o cabeçalho (dentro do teto H1, um comportamento só).

O cartão I-152 pede a trava contra o fechamento duplo, e é isso que entra, sem mais:
- `travar_pr` roda depois do `--dry-run` (que sai antes e não toca a trava) e antes do `--limpar` e do passo 1. O `--lote`, o `--laco` e o `--promover` saem antes. O item de lote é um processo próprio e pega a trava da sua branch.
- A trava nasce por `ln` sem `-f` de um arquivo já gravado, então não fica pela metade. A chave é o sha256 (`python3 -I`) do `url_normal` do origin com a branch, sem passar pela config de filtros (GIT-NEUTRO).
- Trava `rodando`: no mesmo espaço de pids, pid vivo com a mesma hora de início para com 4. Pid morto ou reciclado é liberado. De outro espaço de pids, ela prende até 6 h e a mensagem traz o `rm`.
- `mesclado`: vence em 24 h. Na rodada normal para com 4 e aponta o `--limpar`, que a libera; a liberação de `--limpar` imprime "trava morta", mas o motivo diz que o `--limpar` a apaga.
- Liberação de trava morta por `mv` atômico com releitura. A corrida de 3 sessões fica no A1.
- O `fim()` relê a trava antes do `rm` e só apaga a própria. O `parar_trava` zera a `trava_minha` antes do `exit 4`, então a segunda sessão nunca apaga a da primeira.
- `marcar_mesclado` roda depois do merge provado (dentro de `ja_mesclado = 0`). Um recomeço do 2b que mescla sobrescreve a trava do pai com `mesclado`, e o `fim()` do pai não a apaga, porque ela já não é a dele.
- Herança no `--trazida`: o filho só herda com `--trazida`, com o pid da trava igual ao `$PPID` e com `FORGE_FECHAR_LOTE_PAI` igual ao `$PPID`. Isso casa com a chamada da linha 1327.
- O código 4 cai no "parou" do `--lote` (linha 1527) e no `*)` do `--laco` (linha 1612), sem mudança neles, como o PR diz.

O risco declarado está no PR: KILL dentro do sandbox, onde cada comando tem outro espaço de pids, prende o PR por até 6 h, com o `rm` impresso. Ele não bloqueia: TERM, INT e HUP passam pelo `fim()`, e a parada é para o lado seguro.

Testes: os 12 testes exercitam o script de verdade (duas sessões reais com o `forge-check` preso, `mv` falso para a corrida e a falha, pid morto e reciclado, outro espaço de pids, `mesclado` recente e vencido, herança do 2b, pasta que não se cria), sem ler a fonte. O ambiente é o de `test_fechar.Fechar`. Rodei um por vez, com a carga abaixo de 8 (3,37 na partida):
- `python3 -m unittest tests.test_fechar_trava_pr`: 12 testes, OK.
- `bin/forge-mutante tests/mutantes/v049-fechar-trava-pr.json tests/mutantes/v049-fechar-trava-pr-2.json`: rc=0, M1 a M15 morreram (M14 e M15 por erro, A4).
- `bin/forge-mutante --cobertura --base a9fa23d7`: rc=0, "não coberto: bin/forge-fechar", porque a ferramenta não analisa shell. Conferi à mão: cada linha de guarda nova (`if`, `||`, `exit`, `die`) tem um mutante, de M1 a M15. Só o `*)` sem operador fica fora (A3).
- `shellcheck -x bin/forge-fechar`: sem saída.

CI do head lido em `gh pr checks 1176`: todos os checks concluídos e verdes no `d0200514`, inclusive suíte 1/10 a 10/10, instalação, verificações longas e catraca (conferência). Os ignorados são só os jobs de push na develop.

- ci: d0200514d008aa7aa5cc13f0b3ffd08f4b2aa364 verde
