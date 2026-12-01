---
tipo: review
contrato: 1
pedido: release-0.48.6
branch: melhoria/v048-marca-0486
commit: effbe75d29bb8ba98279fafc4902830b759f2b82
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: release-0.48.6, marca da 0.48.6 e leva contra a main (E2.1)

1.ª rodada, no head effbe75d do PR #1118 (o `Revisar-sha` do brief), numa cópia de revisão própria (`~/.forge-contrib/wt/v048-marca-0486-tech-lead-2`, criada pelo `forge-copia clone --revisao`). Revisei a marca (`320346ff..effbe75d`, um commit) e a leva `origin/main..effbe75d`: 21 PRs mesclados na `develop` desde a v0.48.5 e a própria marca. A leva soma 168 arquivos, com 8.539 inserções e 163 remoções.

## CI
- ci: effbe75d29bb8ba98279fafc4902830b759f2b82 verde

`gh pr checks 1118` no head effbe75d: os runs CI 46737661050, Catraca 46737661347 e Espera 46737661148 dão `pass` na suíte 1/10 a 10/10 (python 3.12), na bateria (passos, verificações longas, python 3.14, pareceres), na instalação de ponta a ponta (python 3.14), no teto de pulados, na árvore já provada na develop, na catraca e na catraca (conferência). Só `bateria (espera parecer)` segue `pending`, porque espera os pareceres. Os jobs do push na develop aparecem `skipping`, como deve ser num PR. Não rerrodei a suíte. À mão rodei só `bin/forge-changelog conferir-release`, que dá `ok: changelog.d/ sem fragmentos pendentes`.

## Marca
- **Versão:** `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` passam de 0.48.5 para 0.48.6, uma subida de patch da série de releases. A main está em 0.48.5. O `CHANGELOG.md` abre `## [0.48.6] - 2026-12-01` acima da 0.48.5 e não remove linha nenhuma.
- **Fragmentos:** a marca apaga 21 fragmentos, um por PR da leva. Contra a main, `changelog.d/` fica só com o `README.md`. A seção 0.48.6 tem 21 entradas: 9 em Adicionado, 3 em Alterado e 9 em Corrigido. Cada entrada corresponde a um fragmento apagado.
- **Diff da marca:** são 24 arquivos (os 2 manifestos, o CHANGELOG e os 21 fragmentos), sem código. O corpo do PR bate com o diff, inclusive na contagem de 21 itens (20 no corte e o #1108, que veio pela develop atual), confirmada pela DECISÃO DO DONO de 2026-12-01 17:26.

## Leva contra a main
- **PRs:** `git log --first-parent origin/main..effbe75d` mostra 21 merges, de #1095 a #1108, e a marca. São exatamente os 21 itens da tabela do corpo do PR #1118, sem item faltando nem sobrando, e os 21 estão `MERGED` na `develop`.
- **Pareceres por item:** procurei por `branch: melhoria/v048-<slug>` em `docs/reviews/`, `docs/qa/` e `docs/security/`. Cada um dos 21 itens tem os três pareceres gravados, todos `aprovado`.
- **Regras e invariantes:** contra a main, `tests/config.json` muda em dois pontos.
  - O #1094 acrescenta a invariante do `forge-abrir-pr`.
  - O #1105 troca, na invariante do R-WIP, "as tarefas pesadas uma por vez" por "as tarefas pesadas pela carga e memória". Esse é o afrouxamento declarado e rotulado.
  - Em `docs/regras/` muda só o `README.md`, na mesma frase do R-WIP. `tests/fixtures/metricas-texto.json` não muda: o #1111 reescreve duas linhas de skill sem subir o teto.
- **Mutantes antigos:** as declarações tocadas em `v0434-integracao-2`, `v0474-h1-ferramenta`, `v0479-pv-b2-regerar` e `v0481-s1-status-3` acompanham o código que se moveu. Nenhum mutante sai e nenhum fica mais fraco. Na troca de `v0474-h1-ferramenta`, o mutante passa a cobrir a guarda nova (`if not e_codigo(nome): continue`).
- **Teste de sentido mudado:** o #1112 troca `test_registro_fora_do_prazo_nao_vira_interrompido` pelo comportamento novo: o agente que passa do prazo vira interrompido com o motivo `tempo`. O PR declara isso e o teste novo cobre o caso. Não é regra protegida e não afrouxa controle.

## Regras afrouxadas desde a 0.48.5 (para o PR homolog → main)
Cruzei `gh pr list --label afrouxa-regra --state merged --base develop` com os 21 merges da leva. Depois do #1092 (o último da 0.48.5), aparecem exatamente os 8 PRs da tabela do corpo do #1118. Pelos eventos `labeled`, todos receberam o rótulo do login do dono do repositório em 01/12 (UTC). Os 13 PRs restantes da leva não têm o rótulo.

| PR | Afrouxa de fato | Regra / alcance (conferido no diff) | Decisão | Rótulo (UTC) | Destaque no título |
|---|---|---|---|---|---|
| #1101 | sim | `tests/catraca.py`: `DIA_A_DIA` = `hooks/conformidade.py` e `bin/forge_tamanho.py` dispensam o rótulo com parecer de segurança publicado `afrouxa: não` e diff que não afrouxa; o núcleo de PROTEGIDOS segue pedindo | DECISÃO DO DONO 2026-11-30 07:04 (v048.md:342) | 17:40 | sim |
| #1105 | sim | invariante R-WIP em `tests/config.json` e `docs/regras/README.md`: sai "uma por vez" | DECISÃO DO DONO 2026-11-28 07:56 (v048.md:288) | 15:13 | sim |
| #1098 | não | `bin/forge-check decisoes --abertas`, só acrescenta | - | 11:42 | sim |
| #1102 | não | `bin/forge_erros.py` | - | 14:07 | não |
| #1108 | não | `hooks/conformidade.py`: só o texto da recusa em `.git/objects/` (`OBJETO_DO_GIT`) e a comparação do genérico com os dois textos | - | 19:55 | sim |
| #1109 | não | `bin/forge-fechar`, passo 1 e P2 | - | 16:58 | não |
| #1113 | não | `bin/forge_tamanho.py`: arquivo de código sem contagem vale teto + 1, endurece o H1 | - | 17:51 | sim |
| #1116 | não | `bin/forge-testes`, 1 linha | - | 19:29 | não |

Conferi as duas decisões citadas nas fontes. O texto da de 30/11 07:04 diz, entre aspas, "ferramentas do dia a dia com parecer da segurança 'não afrouxa', conferido pela ferramenta, dispensam o rótulo; o núcleo leva rótulo". O da de 28/11 07:56 diz "sem limite fixo de quantidade [...] a execução pesada espera a vez quando a memória livre estiver abaixo de 4 GB ou a carga acima de 12". Os dois PRs que afrouxam de fato trazem o destaque no título com o motivo, como pede o `.claude/CLAUDE.md`. Nos seis rotulados sem afrouxamento real, o corpo traz `Rótulo: sem afrouxamento real (catraca)`. Três deles (#1102, #1109, #1116) não têm o destaque no título, mas nenhum afrouxa, então não há achado. A marca #1118 não afrouxa nada.

## Parecer
Aprovado. As duas versões batem, e os 21 fragmentos entraram no CHANGELOG (21 entradas) sem perda e foram apagados. A leva contra a main tem os 21 itens esperados, cada um com os três pareceres aprovados. A tabela de regras afrouxadas do corpo do PR #1118 confere com os rótulos e com os diffs: são 8 PRs rotulados, e dois afrouxam de fato (#1101 e #1105), cada um coberto por uma DECISÃO DO DONO. O CI do head effbe75d está verde, com a instalação de ponta a ponta incluída.
