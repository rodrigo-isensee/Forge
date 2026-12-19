---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-parecer-status-v0
commit: 1fb7724f99398e00153aaf0f9d2b657dfd5c2b79
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (E1.2811, PR 1582, primeira rodada)

Gatilhos: controles-do-forge (`tests/catraca.py`, `bin/forge_pareceres.py`), autorizacao (quem faz contar um parecer aprovado).

- ci: 1fb7724f99398e00153aaf0f9d2b657dfd5c2b79 verde (CI run 50192362807: suíte 10/10, instalação, baterias, mutação das specs do diff; catraca run 50271120631). Só `bateria (espera parecer)` fica pendente, à espera dos pareceres deste head.

Lido: o diff inteiro contra a `develop` (1e30b979..1fb7724f, 7 arquivos). O modelo de ameaças da branch (`docs/security/ameacas/v049-g2-parecer-status-v0.md`, E1.2681) é meu e vale como está.

## A1 do modelo (replay do comentário): fechado nos dois leitores
- CI: `tests/catraca.py:2481-2484`. Na `conferir_publicacao`, o comentário do status mais novo apontado por mais de um status da dona no contexto dá `diverge`. A contagem é pelo `id` do status (o `quando` já exige `id` inteiro; o JSON do CI traz `id`, `.github/workflows/ci.yml:715`), então o commit repetido em `commits` não duplica.
- Local: `bin/forge_pareceres.py:322` e `:331-337` (`repetido`). No `vigentes`, o vigente repetido vira `None` e não volta a um anterior (C0-1). Os dois leitores do `forge-check pr` (`bin/forge-check:2446`, `:5045`) e o `forge-vigia` (`bin/forge-vigia:79`) passam por aqui.
- Testes: `tests/test_pareceres_status_replay.py`. A S1 do modelo nos dois leitores (`test_r12_status_regravado_apos_reprovado_nao_vale`, `test_c0_status_regravado_apos_reprovado_nao_vale`), a regravação noutro commit do PR e o corpus legítimo da seção 4 (fluxos 1, 3 e 4, C12). Rodados aqui: 17 testes, OK. As 7 guardas da spec `tests/mutantes/v049-g2-parecer-status-replay.json` morrem no job de mutação do CI.
- Sem caminho novo a parecer forjado: a mudança só acrescenta recusa e não cria aceite. O `publicar` cria um comentário por status (`bin/forge_pareceres.py:423-436`), e nenhum outro gravador regrava status de parecer, então a regra não quebra fluxo legítimo. Outra conta não dispara a regra, porque o filtro pela conta vem antes (M1.2). Variação de grafia do id (`0101`) conta pelo `int` e cai também no `html_url`.
- Resíduo conhecido, sem mudança: no CI, a dona que posta um comentário novo com o corpo antigo e um status novo segue aceita, porque o CI não tem o registro M4.1. É o T4 com o limite da Emenda CA (ADR 0019). Localmente, o M4.1 recusa esse caso.

Afrouxamento real: não. O diff só acrescenta uma condição de recusa aos dois leitores e mapeia o teste novo no `bin/forge-testes`. Nenhum caminho que aprovava passa a aprovar.

## Achados
- A1 (recomendado) tests/catraca.py:1446 · terceiro leitor da família sem a regra do A1: `origem_do_parecer` escolhe o status mais novo, e `parecer_publicado_nao_afrouxa` dá a dispensa do rótulo (C8) com o status antigo regravado depois do reprovado (sonda no detalhe). Aplicar a mesma contagem por id.

## Sondas

## Detalhe dos achados
**A1 · média · terceiro leitor sem a regra.** Evidência: `tests/catraca.py:1435-1446` (`origem_do_parecer`, `max` sobre os status do contexto) e `:1449-1463` (`parecer_publicado_nao_afrouxa`). Ali o registro é montado a partir do próprio status, então o `conferir` aceita a regravação. Varri a família contra o A1: `conferir_publicacao` e `vigentes` estão fechados; este leitor ficou de fora. O `ler` (`bin/forge_pareceres.py:235`) não tem chamador e o `agregado` só é chamado dentro do `publicar`, então nenhum dos dois abre caminho.
- Caminho de ataque: uma sessão com o token da dona (T4) regrava, por POST cru, o status `parecer-seguranca` aprovado com `afrouxa: não` depois do `reprovado` da segurança, no mesmo commit de origem. A catraca dispensa o rótulo do dono para as mudanças do dia a dia (`sem_os_dispensados`), apesar do reprovado. O job `bateria (pareceres)` pela `conferir_publicacao` já barra esse replay quando a classe exige a segurança. Não provei que a exige em todo PR com mudança do dia a dia, por isso não marco como não explorável.
- Prova (sonda, `gh` e `git` falsos, sem rede): `python3 -I <scratchpad>/v049-seguranca/sonda_c8.py <cópia> 0|1`, com statuses id 1 (aprovado, comentário 101), id 2 (reprovado, 102) e, com 1, o id 3 igual ao id 1. Espera: False nos dois. Obtido: `C8 sem replay -> False` e `C8 replay -> True`.
- Correção mínima: em `parecer_publicado_nao_afrouxa` (ou em `origem_do_parecer`), recusar o status cujo id de comentário é apontado por mais de um status, contando pelo `id` do status. A contagem é a mesma de `tests/catraca.py:2482-2483` e vale para todos os status do contexto da conta nos commits da busca. Teste: a entrada da sonda deve dar False. Esforço P. Dono: o autor do PR (`tech-lead`, dono da catraca). O modelo de ameaças passa a listar o C8 como terceiro leitor do A1.

## Riscos aceitos e ferramentas
Sem risco aceito. Rodados aqui: o módulo de teste novo e a sonda C8, no scratchpad, sem rede. As ferramentas de segredos, de workflow e de SAST da skill não estão no PATH (lacuna). Não rodei a suíte inteira aqui: vale o CI do head.
