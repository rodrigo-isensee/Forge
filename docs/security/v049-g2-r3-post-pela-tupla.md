---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r3-post-pela-tupla
commit: 66d207291d6e186b069b7b04079670bd5f3456de
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049, corte R3 do G2 (PR 1205, E1.340)

Gatilhos: controle do Forge (bin/forge_pareceres.py e bin/forge-check protegidos), gravação de status de parecer (portão do merge).

## Resumo
Diff lido: 32df55bf..66d20729 (ad6f65af e 66d20729). Os quatro POST do `publicar` (comentário e três status) e a releitura do comentário passam a ir a `--hostname <host>` e `repos/<dono>/<repo>` da tupla que o `pr_aberto` conferiu contra o `origin` (`bin/forge_pareceres.py:154-157`, `:161-165`, `:368`, `:372-386`); o `parecer agregar` grava na mesma tupla (`bin/forge-check:4589`). Fecha a M18.1 A2 do desenho (R3, critério de parada post-desviado). Afrouxa: não. Nenhuma conferência saiu nem ficou mais fraca: a comparação da URL do PR com o `origin` (`:154-156`), a M1.4 (`:369`, conta aceita pela dona do `origin` em `:52-55`) e o filtro de criador na contagem (`agregado`, `vigentes`) seguem iguais; o destino do POST só ficou mais estreito.

Pergunta fixa do G2 (quem pode gravar ou fazer contar um status aprovado e por qual caminho): gravar, qualquer sessão com token de escrita no repositório do `origin`, pelo `forge-check parecer publicar` ou `parecer agregar`, agora só nesse repositório. Fazer contar: só o status cujo criador é a dona do `origin` (M1.4) com descrição do `publicar` e comentário íntegro registrado na pasta de controle (M4.1, M5.3); o merge recalcula o agregado no passo 3b do `forge-fechar` (`bin/forge-fechar:2281-2283`), que recusa sem `success`. O corte não abre caminho novo para isso.

Sonda do brief (o POST não vai a outro repositório), por um script que carrega o módulo do Revisar-sha com `gh` e `origin` falsos: com `GH_REPO=outro/projeto`, 4 POST e a releitura em `github.com:dono/repo`; com `GH_HOST=evil.example`, idem; com o `origin` trocado para outro host e dono depois da conferência M1.4 (entre conferência e escrita), os 4 POST e a releitura seguem em `github.com:dono/repo`. O teste `test_c23_post_vai_ao_repositorio_do_origin` prova o caso do `GH_REPO` com host de empresa; `tests.test_forge_pareceres` rodou local: 178 testes, OK.

A2 recomendado do review (`gh api user` em `:369` e `gh pr list` em `:143` sem `--hostname`/`--repo`): não explorável. O `gh pr list` é leitura cujo resultado só vale se a URL do PR casar a tupla do `origin` (`:154-156`); `GH_REPO` ou `GH_HOST` noutro lugar devolvem um PR de outra URL e o `publicar` recusa antes de gravar (falha fechada; quem consegue isso é o próprio dono do ambiente, que só nega a si mesmo). O `gh api user` é só uma recusa antecipada: com `GH_HOST` noutro host, compara o login de lá com a dona do `origin`, mas o POST vai ao host da tupla com o token desse host, e um status criado por outra conta não conta na leitura (filtro de criador, M1.4/M1.2). Nenhum dos dois decide destino nem contagem. Alinhá-los à tupla é higiene, como o review registrou.

Observação fora do delta (vira cartão, G1.2, sem achado nesta rodada): o `agregado` chamado pelo `publicar` (`:385`, função em `:168-178`) relê o `origin` em `contas_aceitas` e `statuses_de` em vez de receber a tupla. A sonda mostrou que, com o `origin` trocado no meio da execução, a leitura do agregado vai ao outro repositório e o estado calculado lá é gravado no repositório certo. Não explorável para o merge: o passo 3b do `forge-fechar` recalcula o agregado a partir do `origin` antes de mesclar e recusa sem `success`; e trocar o `origin` da cópia exige escrever no `.git/config`, que o sandbox protege (ADR 0009). Cartão proposto ao tech-lead: o `agregado` recebe `repo` (e a conta aceita) do `pr_aberto`, como os POST agora recebem.

CI do head 3f221b21 (pareceres depois do código, sem código novo): todos os jobs de código verdes, instalação de ponta a ponta inclusa; só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, que esperam este parecer e o rótulo do dono.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O cartão do `agregado` pela tupla está descrito no resumo (severidade baixa, esforço P, dono tech-lead).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `tests.test_forge_pareceres` local e a sonda descrita acima (script local, `gh` falso, sem rede). Nenhuma varredura de segredos ou dependências se aplica ao diff (só código interno, sem dependência nova).
