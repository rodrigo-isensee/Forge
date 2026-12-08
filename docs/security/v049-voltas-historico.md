---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-voltas-historico
commit: bd60e7553d6a35f439d92ac0b9296e61e9139658
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (PR 1318, voltas pelo Histórico, E1.953)

1ª rodada, head bd60e755 (cartão VOLTAS-NAO-MEDIDO-NO-V049). Li o diff inteiro contra a develop: `bin/forge_voltas.py` (leitor novo e total), `bin/forge-testes` (uma linha no mapa), os dois mutantes realinhados (só o texto do `de`/`para`, mesma guarda) e as três specs novas. CI do head pelo `gh pr checks` da branch: suíte 1 a 10, instalação, bateria e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: bd60e7553d6a35f439d92ac0b9296e61e9139658 verde

Teste do delta, um por vez (`FORGE_SUITE_PROCS=1`): `python3 -m unittest tests.test_voltas_historico`, 13 testes OK. No pedido real (`voltas --pedido v049 --raiz-pedidos` da área de contribuição): `voltas=66 … selos=1015 sem-prova=0` em 0,40 s.

## Gatilhos
Gatilhos: leitura de arquivo nomeado por dado do repositório (nome vindo do `## Histórico`), análise de entrada livre com teto de tamanho

## Achados

## Sondas

## Detalhe dos achados
**O arquivo nomeado pelo Histórico não sai de docs/briefs.** Caminho: o nome só entra pelo `SELO` (`bin/forge_voltas.py:154`, igual ao `BRIEF_SELADO`, com teste de deriva), cujo nome é `[A-Za-z0-9][A-Za-z0-9._-]*\.md` depois de `docs/briefs/`: sem barra, sem `..` isolado, sem absoluto; e `:204` ainda toma só o `name`. Link: `:166` abre com `O_NOFOLLOW` (link no último componente recusado) e `O_NONBLOCK` (fila não trava). Pasta, fila e dispositivo: `:169` exige `S_ISREG` pelo `fstat` do mesmo fd (sem corrida entre conferir e ler). Tamanho: `:173` lê no máximo teto+1 e acima do teto é sem prova, sem ler mais. Prova: `:176` só aceita os bytes cujo sha256 está no conjunto selado daquele nome; a saída é só contagem, nunca texto do arquivo. Mais estrito que o leitor do portão (`voltas_da_branch`, que segue link pelo `is_file`).

Sondas executadas (não provam bloqueante; ficam aqui, não no bloco): nome `docs/briefs/../fora.md`, `docs/briefs/sub/../../fora.md` e `/etc/fora.md` no Histórico → nenhum selo casa, sem linha `historico:`; link para arquivo fora, link para `/dev/zero`, fila nomeada, link para fila e arquivo esparso de 4 GiB → `sem-prova=1`, `voltas=nao-medido`, 0,25 s cada, sem travar nem ler o alvo; mesmo nome selado duas vezes → uma volta.

**Dado ausente nunca vira zero.** Pedido sem selo: `None`, sem linha e conta em `nao-medidos` (ataque 2). Todos os selos sem prova: `:220` troca tudo por `nao-medido` e o total o conta em `nao-medidos` (ataque 3). Parte sem prova: a linha do pedido mostra `sem-prova=K` ao lado das provadas, escolha consciente do desenho (somar o que não se leu seria inventar). Minutos: `:302` dá `nao-medido` quando todos os somados vêm do Histórico, que não tem minutos.

**Sem volta em dobro.** `:297` soma o Histórico só no pedido sem movimento no quadro e sem linha de brief (uma fonte por pedido; ataque 6 confere o total igual ao do quadro); dentro do Histórico, os selos agrupam por nome (`:204`), então o brief reselado é uma volta.

**Observado, sem achado (proporcionalidade).** (1) A pasta `docs/briefs` sendo ela mesma um link é seguida (o `O_NOFOLLOW` vale só no último componente), como em todo leitor de briefs da casa; o conteúdo continua preso ao sha256 selado e a saída é contagem, então não há o que ganhar. (2) `:198` lê `docs/pedidos/<nome>.md` com `read_text`, sem teto nem `O_NOFOLLOW`, no mesmo padrão de `dependencias_do_pedido` no forge-check; o nome vem do argumento de quem roda ou dos dados do próprio dono (quadro e pasta de pedidos), sem fronteira de confiança cruzada, e o pior efeito seria travar um comando local de métrica. Fica como nota, não como recomendação.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a spec nova, sondas locais em pastas temporárias do scratchpad e a medição no pedido real (só leitura). Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna); o delta não traz segredo, dependência nem workflow.
