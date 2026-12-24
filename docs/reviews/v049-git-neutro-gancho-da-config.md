---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-neutro-gancho-da-config
commit: 3cde352f726017a47c0d87da5a8b40a9ad275ecb
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-git-neutro-gancho-da-config (PR 1725, E1.3899)

## Achados
- A4 (bloqueante) bin/forge-check:12171 · A condição nova `next(itens, None) is None` não tem mutante declarado (R-QA): reprova a catraca, e o rótulo sozinho não libera essa regra. Declare-o em `tests/mutantes/v049-git-neutro-gancho-da-config-4.json`, sem isenção.

## Sondas
- S1 · `bin/forge-mutante --cobertura --base origin/develop` · espera: rc=0, toda condição coberta · obtido: rc=1, `sem mutante · bin/forge-check:12171 · next(itens, None) is None`

## Parecer
Reprovado só pelo A4, que nasceu no conserto desta volta. O código está certo; falta a declaração do mutante, sem mudar código nem teste.

Achados da rodada anterior, os três fechados e sem isenção nova:
- A1 fechado: a mensagem passa por `sem_controle(quais)`; o teste da saída sanitizada está verde.
- A2 fechado: `versao_do_git` usa `env=env_limpo()`; o teste do ponto único está verde.
- A3 fechado: o submódulo fora do sparse-checkout, com a pasta ausente, não recusa mais a cópia.

Delta lido: `7653600c4..3cde352f7`.

A4: a linha já tem teste de comportamento. Trocada em memória por `return False`, caem 2 casos, entre eles `test_submodulo_de_pasta_vazia_nao_recusa`; por `return True`, caem 4, entre eles `test_estado_da_worktree_nao_roda_a_isca_e_recusa`. Basta declarar uma das duas trocas com o teste correspondente. A spec 4 tem um mutante só; as outras três já têm 8 cada.

`pasta_sem_conteudo` é segura nos usos que tem:
- Cópia já criada e worktree da entrega: o `status` vem antes. A pasta apagada à mão, o arquivo comum e o link no lugar dela aparecem como mudança e recusam. Só a ausência que o próprio git dá por limpa passa, e nela não há conteúdo a conferir.
- `forge-patch`: a mesma ordem, com o `status` antes; `--untracked-files=no` não esconde essas mudanças.
- Aviso do `docs`: só deixa de avisar quando não há pasta com conteúdo; a remoção segue no delta.
- Pasta que não se lê, por outro erro, continua contando como não conferida.

Catraca vermelha por três motivos, não dois:
- `bin/forge-check` é arquivo protegido: espera o rótulo do dono.
- A contagem de pulos em `tests/` subiu de 41 para 43: espera o rótulo do dono.
- O A4: some com o mutante declarado.

afrouxamento real: não. As conferências mudadas recusam mais do que na `develop`; a exceção desta volta só devolve o caso da pasta ausente ao comportamento que já havia. Nenhuma regra, bloqueio ou asserção existente saiu.

Provas:
- Local: `tests.test_git_neutro`, `tests.test_forge_patch` e os dois testes do A1 e do A2, 78 casos, OK, 1 pulado (git 2.53).
- CI do commit revisado: as dez partes da suíte, o teto de pulados e a mutação das quatro specs verdes; vermelha só a catraca.
- Teste que pode ser pulado: rodou no CI, com git 2.56.1. O módulo está na parte 10/10, que terminou em `OK`, com 0 pulados.
- Leituras do git: o delta não acrescenta nenhuma fora do caminho protegido.
