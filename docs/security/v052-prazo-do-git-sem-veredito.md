---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-prazo-do-git-sem-veredito
commit: efa946e419b063b543ef4eb4d144cd0fe6483e2e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.392 (PR 1788), volta por delta

Aprovado. O bloqueante da rodada anterior está fechado, e as duas voltas (E900.372 e E900.396) só mexeram em dois arquivos de teste.

Gatilhos: CI/CD (o passo de mutação lê o código de saída de `bin/forge-mutante`).

- ci: efa946e419b063b543ef4eb4d144cd0fe6483e2e verde

## Delta lido
`dc15652d..efa946e4`: `tests/test_testes_tocados.py` e `tests/test_prazo_do_git_sem_veredito.py`, além do parecer de QA. O `forge-check parecer delta` não lista nenhum arquivo do domínio de segurança. As duas ferramentas não mudaram desde o parecer anterior, e o que ele aprovou nelas segue valendo.

## Achado anterior
- A1: fechado. A lista esperada em `tests/test_testes_tocados.py:715` inclui `test_prazo_do_git_sem_veredito`. O teste passa na cópia de revisão, e a parte 1/10 da suíte, antes vermelha, está verde.

## Respostas às perguntas
1. **O teste novo prova a causa do mutante que vivia numa rodada e morria na outra?** Sim. O teste carregava a ferramenta pelo compilado em cache, que vale por data e tamanho do arquivo. Um mutante de mesmo tamanho, gravado no mesmo segundo, era trocado pelo compilado do original e parecia vivo. Agora a ferramenta é compilada do texto (`tests/test_prazo_do_git_sem_veredito.py:31`). O teste `Carga` falha com o carregador antigo e passa com o novo.
2. **A explicação vale para os mutantes da spec?** Sim. Numa cópia de brinquedo com o compilado do original e a mesma data, o carregador antigo deixa vivos os três mutantes que trocam a saída 2 por 1, os únicos de mesmo tamanho. O novo mata os oito.
3. **Alguma asserção saiu?** Não. Nenhuma foi retirada nem afrouxada: entrou um teste com duas asserções, e a lista esperada continua exata, com um nome a mais.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Em relação à develop, nenhuma recusa, teste, asserção ou check saiu. O delta deixa a prova mais rígida: um mutante deixa de escapar por causa do cache.

## Provas
- Testes do diff na cópia de revisão: 10 testes, `OK` (os 9 do módulo do prazo e o da lista).
- Comparação dos carregadores na cópia de brinquedo, com os oito mutantes da spec: antigo, cinco mortos e três vivos; novo, oito mortos.
- CI do commit revisado, lido com a rodada terminada: as dez partes da suíte, a mutação da spec do pedido, a instalação, as verificações longas e a catraca estão verdes. O log da mutação não foi lido; vale a conclusão do check.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, os testes do diff e a comparação acima. Suíte e mutação só no CI.
