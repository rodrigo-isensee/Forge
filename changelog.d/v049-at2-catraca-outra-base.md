### Corrigido
- forge-fechar: o check exigido no passo 6 só conta se vem de rodada pull_request deste PR com base develop (check de dispatch, de push ou de PR de outra base no mesmo sha deixa de valer; AT2-CATRACA-OUTRA-BASE, RB2, v049 E1.2615)
- forge-fechar: o passo 6 também recusa se outro PR tem o mesmo head (commits/SHA/pulls), pois o pull_requests[] da rodada lista os PRs abertos do head, não só o que a disparou (volta 1 do PR 1573)
- forge-fechar: o passo 6 lê os PRs do head por pulls?head=<dono>:<ref>&state=all (a lista por branch traz o fechado sem merge, que commits/SHA/pulls omite) e só conta a rodada da própria branch (volta 2 do PR 1573)
