---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-protocolo-vazio
commit: 7e09b1b8ba8bd8b8667f405dde257b0aeef7f205
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (PR 995, 1ª rodada, E14.255)

Escopo: diff `a25d07ab..7e09b1b8` (hook `conformidade`, `SEM_PROTOCOLO`; teste irmão; mutante novo; M32 de `v0481-f1p2-c1b2-4.json`; `docs/hooks.md`; fragmento do changelog). Mitigações citadas: M10.1 e M20.1 de `docs/security/ameacas/g2-parecer-status.md`.

## Gatilhos
Gatilhos: hook de controle (conformidade), execução de configuração da cópia, ADR 0003 item 2 (sem rede no hook).

## Achados
- A1 (bloqueante) hooks/conformidade.py:313 · O valor vazio não é lista vazia: o git divide "" em um nome "" e libera o transporte de nome vazio. Com remote.origin.vcs vazio e alias.remote- na config da cópia, o cat-file da lista roda o shell do alias no hook (S1, S2). explorável: S2
- A2 (recomendado) docs/hooks.md:77 · O texto, o comentário em hooks/conformidade.py:311 e changelog.d/v048-protocolo-vazio.md:2 afirmam que o vazio não libera nenhum transporte; a sonda S1 desmente. Alinhar ao mecanismo da correção de A1.
- A3 (recomendado) tests/test_conformidade_pareceres.py:518 · O teste e o mutante só cobrem vcs=none com helper no PATH; falta a família: vcs vazio e vcs=none com alias.remote-<nome> na config da cópia, sem nada no PATH (o alias dispensa o helper).

## Sondas
- S1 · cópia com extensions.partialClone=origin, remote.origin.promisor=true, remote.origin.vcs="" e alias.remote-="!touch M"; `GIT_ALLOW_PROTOCOL= git -c protocol.allow=never cat-file -e refs/remotes/origin/develop:x` (ref para objeto ausente) · espera: M ausente · obtido: M criado
- S2 · fixture ParecerDeItem no head 7e09b1b8 + vcs vazio + alias.remote- "!touch MARCA_ALIAS" e libera_write(ITENS[:1]) pelo hook conformidade, PATH da fixture · espera: MARCA_ALIAS ausente · obtido: MARCA_ALIAS criada

## Detalhe dos achados
**A1.** Evidência: `hooks/conformidade.py:313` (`SEM_PROTOCOLO = {"GIT_ALLOW_PROTOCOL": ""}`), usado em `hooks/conformidade.py:2804-2805`; o `git()` de `bin/forge-check:606-607` repassa o vazio ao ambiente. No git, a lista do ambiente definida é sempre dividida por `:`, e "" vira um item "" (nenhum valor definido produz lista vazia). Na tabela das sondas locais (git 2.43): `allow=none` libera só `vcs=none`; `allow=""` libera só `vcs=""`; a variável ausente recusa os dois (mas aí volta o A5: `protocol.<nome>.allow` da cópia vence a `-c protocol.allow=never`). O PR troca o transporte liberado de `none` para o de nome vazio; não fecha o A6. Agravante achado aqui: o helper é rodado como `git remote-<nome>`, e o git resolve o alias da própria config da cópia (`alias.remote-<nome>=!<shell>`), então não é preciso nenhum `git-remote-*` no PATH do hook: vale também para `none` (sonda local com `alias.remote-none`, marca criada) e para nome longo (o truque de NAME_MAX não fecha, o alias não é arquivo). Caminho de ataque: o agente que escreve a config da sua cópia (mesma premissa do A5 e do A6) faz o hook, que roda fora do sandbox do Bash, executar shell arbitrário na primeira gravação de parecer de item. Severidade: alta (execução de código fora do sandbox; condicionada à escrita na config da cópia). Correção mínima: acrescentar `GIT_NO_LAZY_FETCH=1` ao `SEM_PROTOCOLO` (mantendo a lista do ambiente e a `SEM_TRANSPORTE`); na sonda local, com ele a busca preguiçosa não roda (aviso "lazy fetching disabled", marca ausente) nos dois casos. A variável existe nas versões corrigidas do git desde a série de 2024 (2.39.4 em diante e a 2.43 desta estação); para git sem ela, segunda camada que falha fechado: com `extensions.partialClone` na config da cópia (leitura de config não executa nada), não rodar o `cat-file` e tratar a lista como presente. Esforço: P. Dono: autor do PR (tech-lead).

**A2.** Os três textos repetem a premissa do brief ("valor vazio não libera nenhum transporte"), desmentida por S1. Correção: descrever o mecanismo efetivo (sem busca preguiçosa) e citar que nenhum valor da lista do ambiente é vazio. Esforço: P. Dono: autor.

**A3.** `test_transporte_chamado_none_nao_roda_no_clone_parcial` (`tests/test_conformidade_pareceres.py:518-538`) passa no head, mas o mutante `C1B2-PROTOCOLO-VAZIO-M1` só troca `""` por `"none"`; o vetor do alias com `vcs=""` passa pelo hook com o código do head (S2). Casos mínimos, cada um sem nada no PATH: (1) `vcs=""` + `alias.remote-`; (2) `vcs=none` + `alias.remote-none`; (3) `vcs=x/../payload` (S9, já existente). Mutante: remover `GIT_NO_LAZY_FETCH` do `SEM_PROTOCOLO`. Esforço: P. Dono: autor.

M10.1 e M20.1: a trava de parecer de item continua barrando o caso legítimo (teste irmão e `test_transporte_de_nome_livre_nao_roda_no_clone_parcial` rodados aqui: 2 testes, OK); o defeito é só o caminho de execução da config da cópia em A1.

## Riscos aceitos e ferramentas
Sem risco aceito. CI do head 7e09b1b8 (run 46244614027): bateria, catraca e suítes 3/5 e 5/5 verdes; suítes 1/5, 2/5 e 4/5 ainda pendentes na hora deste parecer (não afirmo CI verde; o veredito não depende dele). Ferramentas: git local e a biblioteca padrão; sondas só em pastas temporárias, sem rede. Não usei varredor de segredos nem de workflow (o diff não toca segredo nem workflow).
