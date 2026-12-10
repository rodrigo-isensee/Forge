---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutacao-diaria
commit: c0de9dcf25965aaca92600f8ccc7f76364cbd04f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (E1.574, PR 1258)

Rodada 1 no head c0de9dcf. Revisado o diff d2dd4dd2..c0de9dcf:
- `tests/mutantes/lote-s1-scripts.json`: a guarda `[ -O . ]` de `bin/forge-fechar:518` foi declarada equivalente e manteve o teste.
- `tests/mutantes/prepush-projeto-trava-3.json`: a guarda `! -O "$fd"` de `templates/projeto/.githooks/pre-push:290` foi declarada equivalente, sem teste.
- `tests/test_prepush_so_docs.py:483`: no teste do dono da pasta (`-O` em :190), o ramo sem root passa a usar `/usr`.
- `changelog.d/v049-mutacao-diaria.md`.

Nenhum código de produção mudou: o hook do projeto e o `bin/forge-fechar` estão iguais à base.

- ci: c0de9dcf25965aaca92600f8ccc7f76364cbd04f verde
CI (run 47549160077), Obsoletas (47549160016) e Catraca (47549159989) no c0de9dcf, todos com sucesso. O head 2bb1b2b7 só acrescenta `docs/reviews/v049-mutacao-diaria.md` e também está verde.

## Gatilhos
Gatilhos: controle do Forge (prova por mutante e teste da trava do pre-push do projeto e da pasta do log do forge-fechar).

## Conferência
- **Trava sem contorno.** A guarda `[ -L "$trava" ] || [ ! -O "$fd" ]` (`templates/projeto/.githooks/pre-push:290`) e `pasta_confere` (:189-191) não mudaram. O PR só mexe na prova. Declarar equivalente o mutante do `-O` do arquivo aberto não remove a checagem. O mutante do link, na mesma linha, continua com teste.
- **Valor forjado (equivalente falso).** O mutante de `bin/forge-fechar:518` manteve `testes`. Assim, `forge-mutante` o roda: o teste passar confirma a equivalência, e o teste que o mata dá rc 2 (`bin/forge-mutante:1048-1050`). O equivalente declarado também não serve como cobertura de condição mudada (:745). O mutante de :290 ficou sem `testes`. Com eles, rodar como root daria rc 2, porque o teste o mata com chown. Sem root, que é o caso do CI, o teste não alcança o ramo. Isso não muda a situação da prova no CI: antes esse mutante já sobrevivia lá.
- **Leitura que falha / teste vazio (pasta de outro dono).** Com `XDG_RUNTIME_DIR=/`, a remoção da barra final deixava o valor vazio. `pasta_confere` recusava esse valor no `-d`, antes de chegar ao `-O`, e por isso o teste não provava o dono. Com `/usr` (root 755, sem escrita alheia), a execução sem root segue assim:
  - No original, a pasta é recusada pelo `-O` e a trava recua para o HOME (rc 0, a trava não aparece em `/usr`).
  - No mutante sem o `-O`, a pasta é aceita e a abertura da trava em `/usr` falha (:288, exit 1), então o teste cai.

  O ramo root não mudou.
- **Estado do GitHub mentindo.** O PR não toca workflow, rótulo nem leitura de estado remoto. O CI acima foi conferido pelo sha da run, não pelo título.
- **Ataques do corpo do PR:**
  - Ataque 1: conferido no código do `forge-mutante` (citado acima).
  - Ataque 2: conferido pela leitura de `pasta_confere` e de :288. A sonda sem root não roda aqui, porque no sandbox `setpriv` e `unshare` recusam a troca de uid. O diário sem root confirma depois do merge.
  - Ataque 3: `python3 -m unittest tests.test_prepush_so_docs.TravaDaChecagem` deu 11 OK, com 2 pulados (como root).
  - Ataque 4: `forge-mutante --conferir --base d2dd4dd2 --rev c0de9dcf` deu rc 0 ("o trecho de cada spec do diff está no lugar").

## Detalhe dos achados
Nenhum achado de segurança. Duas observações de texto, que vão ao `tech-lead` e não bloqueiam:
- A justificativa do equivalente de `bin/forge-fechar:518` cita a checagem `[ -O "$logdir" ]` na "linha 168", mas ela está em :509. A referência velha veio do campo `guarda` antigo.
- A justificativa do equivalente de `pre-push:290` diz que, sem root, "o ramo não é alcançável". A afirmação vale para o teste. Em produção, um arquivo de outro dono ainda pode existir na pasta: um link físico com `protected_hardlinks=0`, ou um arquivo deixado antes de um chmod. A guarda continua no hook para esses casos. "Não alcançável no teste sem root" seria mais exato.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: leitura do diff, os testes afetados (`TravaDaChecagem`) e o `forge-mutante --conferir`, que só confere o texto e não roda mutante. Nenhum mutante foi rodado, conforme o brief. O diff não toca segredo, workflow nem dependência, então não houve varredura de segredos.
