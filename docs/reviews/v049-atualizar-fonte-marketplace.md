---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-fonte-marketplace
commit: 84a3cad484d3f67d917f35e2c2a899c689870556
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2903), PR 1588, revalidação no head 84a3cad4

Revalidação. Li só o delta `forge-check parecer delta docs/reviews/v049-atualizar-fonte-marketplace.md` (revalida: sim), de `e680e4ec` a `84a3cad4`, em cinco commits. O delta toca `bin/forge-atualizar` (+38/-), `bin/forge-init` (+29), a linha do MAPA de `bin/forge-testes`, o fragmento em `changelog.d/` e as specs `tests/mutantes/v049-atualizar-fonte-marketplace{,-2,-3}.json`, além de `tests/test_forge_atualizar_extra_marketplaces.py` (+200). O que estava aprovado na 1.ª rodada (V4.1, V4.2, V4.4, V4.6) fora do delta não foi relido.

afrouxamento real: não

## Parecer
Aprovado. O A1 está corrigido e provado de novo pelas sondas. A2 e A3 também foram atendidos. O A4 (negocio) segue com o dono e não barra este parecer. Achei um caso novo, vizinho do A1 e anterior ao PR, que fica registrado como recomendado (A5).

- **A1 (V4.3), corrigido.** `recusar_link` (`bin/forge-init:166`) roda antes do laço de cópia e sai com rc 2 sem mudar nada. Recusa um link em qualquer pasta do caminho, e também no arquivo final quando ele é `.claude/settings.json`, `.claude/settings.local.json` (`:185`) ou qualquer arquivo com `--forcar` (`:181-184`). O Python do mesclar agora olha também `destino.parent` (`:100`), e o `O_NOFOLLOW` continua como defesa em profundidade. Sondas S1, S2, S4 e S5 refeitas no head: todas com rc 2 e nada criado ou mudado fora do projeto.
- **A2, atendido.** A linha do MAPA de `bin/forge-atualizar` (`bin/forge-testes:233`) inclui `test_forge_atualizar_extra_marketplaces`.
- **A3, atendido.** A mensagem diz "depois de trocar a fonte (sem trocar ou apagar a entrada, o add volta ao mesmo erro)" antes do comando único (`bin/forge-atualizar:152`). Um mutante de `tests/mutantes/v049-atualizar-fonte-marketplace-3.json` apaga esse trecho e morre.
- **Resto do delta (achados da segurança).** O `autoUpdate` passou a ser lido no nível da entrada, como irmão de `source`, dos dois lados (`mesma_fonte` com `auto_a` e `auto_b`). A leitura do settings agora passa por `fv._ler_limitado` com teto de 1 MiB, sem seguir link e só em arquivo regular, e uma entrada sem `source` ou que não é objeto não decide nada. O código é simples e a interface ficou coerente: os chamadores de `mesma_fonte` passam os dois `autoUpdate`.
- **Mutantes.** `tests/mutantes/v049-atualizar-fonte-marketplace-3.json` declara 13 mutantes, um por guarda nova de `bin/forge-init` e `bin/forge-atualizar`. Os mutantes das outras duas specs do pedido que apontavam linhas mudadas seguiram as linhas novas sem enfraquecer o que mutam. No CI, `mutação (specs do diff)` passou nas três specs do pedido. No local rodei `tests.test_forge_atualizar_extra_marketplaces` (ambiente limpo): 34 testes, OK.
- **Tamanho e forma.** O delta de produção tem cerca de 60 linhas e continua num comportamento só. O fragmento do changelog foi atualizado. Os commits seguem Conventional Commits em português.

- ci: 84a3cad484d3f67d917f35e2c2a899c689870556 verde
`gh pr checks 1588` no head: suíte 10/10, as cinco specs de mutação, instalação, catraca e bateria, todos `pass`. Só `bateria (espera parecer)` está pendente, e os jobs de push na develop e a cobertura informativa vêm `skipping`.

## Achados
- A4 (recomendado) bin/forge-atualizar:438 · (negocio) com o plugin do usuário abaixo da versão nova, o par do incidente (git ref main × github repo) segue parando com rc 1; o aceite 5 virou só a nota. Dúvida ao dono: isso fecha o aceite 5? (aberto, à espera do dono)
- A5 (recomendado) bin/forge-init:181 · sem --forcar, um link pendente num arquivo do modelo que não é settings (.githooks/pre-push, CLAUDE.md, .forge/config.json) passa por estrito=0 e [ -e ] falso; preencher grava fora do projeto (S3). Anterior ao PR e fora do V4.3; cartão: estrito=1 também quando [ -L ] e [ ! -e ]

## Sondas
- S1 · forge-init --nome Demo --sem-sandbox <proj> com <proj>/.claude/settings.json link pendente para HOME/criado-pelo-init.json · espera: rc!=0 e nada criado fora do projeto · obtido: rc=2, "é um link simbólico; não gravo por ele", HOME vazio
- S2 · forge-init --nome Demo --sem-sandbox --forcar <proj> com <proj>/.claude/settings.json link para HOME/alvo.json ({"hooks": {}}) · espera: rc!=0 e HOME/alvo.json igual · obtido: rc=2, HOME/alvo.json igual
- S3 · forge-init --nome Demo --sem-sandbox <proj> com <proj>/.githooks/pre-push (e CLAUDE.md, .forge/config.json) link pendente para HOME/fora · espera: rc!=0 e nada fora do projeto · obtido: rc=0, "criado .githooks/pre-push" e HOME/fora com 19366 bytes e +x (A5, recomendado)
- S4 · forge-init --nome Demo --sem-sandbox <proj> com <proj>/.claude/settings.local.json link pendente para HOME · espera: rc!=0 · obtido: rc=2, HOME vazio
- S5 · forge-init --nome Demo --sem-sandbox <proj> com <proj>/.claude link para HOME · espera: rc!=0 · obtido: rc=2, HOME vazio
