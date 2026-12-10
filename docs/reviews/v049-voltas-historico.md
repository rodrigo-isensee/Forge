---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-voltas-historico
commit: bd60e7553d6a35f439d92ac0b9296e61e9139658
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (VOLTAS-NAO-MEDIDO-NO-V049, PR 1318)

Etapa E1.951, brief v049-tech-lead-540, head bd60e755, base 436483d2. Primeira rodada.

- ci: bd60e7553d6a35f439d92ac0b9296e61e9139658 verde

## Achados
- A1 (recomendado) bin/forge_voltas.py:226 · as origens de uma volta são um conjunto e se sobrepõem (no v049 real: voltas=66, origens somam 109); nem o docstring da linha nem o fragmento do changelog dizem isso, e quem soma as origens lê volta a mais. Uma frase no docstring e no changelog basta.

## Parecer
Aprovado. Faz o que o cartão V1 do desenho software-architect-31 pede, nem mais nem menos: a linha `voltas: <p> historico:` pelos briefs selados e provados no `## Histórico`, origem por portão, total com uma fonte por pedido e `historico=<m>`.

Pontos que o brief mandou conferir:
- **Escape de docs/briefs:** o nome vem da regex do selo (cópia de `BRIEF_SELADO`, sem `/` nem `..`, primeiro caractere alfanumérico) e só o `.name` é usado; `os.open` com `O_NOFOLLOW` recusa o link no último componente, `S_ISREG` no `fstat` do mesmo descritor recusa pasta e fila (com `O_NONBLOCK`, a fila não trava a abertura), e o teto é pelo tamanho lido (`read(teto+1)`), sem a corrida do `st_size`. A leitura ainda exige o sha256 selado e a saída só imprime contagens. A pasta `docs/briefs` ser ela mesma um link não é recusada, igual ao `voltas_da_branch` do forge-check; com a prova pelo sha256, não há gatilho.
- **Ausente nunca vira zero:** sem pedido ou sem selo no Histórico, `None` e o comportamento de hoje; só selados sem prova, todas as contagens `nao-medido` e o pedido em `nao-medidos`; `voltas=0` só com selo provado e sem `Volta-de:` (zero medido, coberto pelo teste do ataque 5). Selado sem prova ao lado de provado sai em `sem-prova=<k>` na linha, como o desenho pede.
- **Sem volta em dobro:** o total soma o Histórico só no ramo `elif`, quando o pedido não tem movimento no quadro nem rodada de brief; o nome selado duas vezes é um conjunto de sha256 e conta uma vez. O teste de convivência com o XPTO fixa `resumo:` byte a byte e o total só com a fonte do quadro.
- **Minutos:** `nao-medido` quando todos os pedidos somados vêm do Histórico, que não tem minutos; os casos antigos (`nao-medidos` sem soma, nada medido) dão a mesma saída de antes.

Tamanho: 97 linhas a mais e 6 a menos em `bin/forge_voltas.py` e 1 em `bin/forge-testes`, dentro do teto H1. Commits limpos, Conventional Commits em português, um por mudança. Fragmento em `changelog.d/` no formato. As cópias das regex e do teto têm o teste de deriva contra o forge-check, decisão registrada no desenho com o cartão de passá-las pelo `ctx`.

Provas rodadas nesta cópia (`/root/.forge-contrib/wt/v049-voltas-historico-tech-lead-2`, FORGE_SUITE_PROCS=1):
- `python3 -m unittest tests.test_voltas_historico`: 13 testes OK em 3,5 s; `python3 -m unittest tests.test_voltas`: 48 OK (1 pulado).
- `bin/forge-mutante` nas três specs do pedido (`tests/mutantes/v049-voltas-historico.json`, `-2.json`, `-3.json`): 22 de 22 mortos; as guardas realinhadas em `tests/mutantes/v0457-f6-4-4.json` (o `continue` da lista, bin/forge_voltas.py:269) e `tests/mutantes/v0480-zero-nao-medido.json` (o total vazio, bin/forge_voltas.py:301): mortas.
- `bin/forge-mutante --cobertura --base 436483d2`: nenhuma condição do diff sem mutante declarado.
- `bin/forge-testes --afetados bin/forge_voltas.py` põe `test_voltas_historico` no plano.
- `bin/forge-check voltas --pedido v049 --raiz-pedidos /root/.forge-contrib`: `voltas=66 … selos=1015 sem-prova=0` e o total `pedidos=1 voltas=66 minutos=nao-medido historico=1`, em 0,6 s.
- CI do head: `gh pr checks 1318` todo verde fora `bateria (espera parecer)`, pendente pelo parecer, como esperado.
