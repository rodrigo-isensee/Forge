---
tipo: review
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 8e91fd51e247d6f048ca93662f72fda4f8cc83d9
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: release-0.50.5, leva da 0.50.5 contra a main (E2.1)

## Achados
- A1 (bloqueante) bin/forge-check:13620 · Com repositório git dentro do projeto, sem `.forge/versao` próprio, a VD-3 deixa de bloquear: a 0.50.4 achava o cache pela pasta do marcador acima; a 0.50.5 só lê `copias_de_estado` e devolve `ok` calada. Veio no #1641, dado como "não, aperta". Sondas S1 e S2.
- A2 (recomendado) bin/forge-upgrade:122 · Projeto que passa à 0.50.5 com o sandbox desligado e depois roda `--ligar-sandbox` fica sem as duas entradas, e a migração não volta (S3). Aplicar docs/engineering/v049-trecho-deny-write.patch no modelo antes da promoção resolve este caso e o do projeto novo.

## Sondas
- S1 · `forge-check pr v1 --raiz <projeto>/app` (`app` é outro repo git, cache do projeto com atraso provado) · espera: rc 1 com "atrás do repositório; a conferência não vale", como na 0.50.4 · obtido: a 0.50.5 não diz nada do atraso e segue a conferência
- S2 · `avaliar_versao` com `.forge` numa pasta acima do repo git e atraso provado · espera: bloqueio, como na 0.50.4 · obtido: (None, '')
- S3 · `forge-upgrade` da 0.50.4 com sandbox desligado, depois `--ligar-sandbox` e `forge-upgrade` · espera: as duas entradas no `denyWrite` · obtido: nenhuma; "projeto já está na versão 0.50.5; nada a fazer"

## Parecer
Reprovado por um defeito provado, o A1: a atualização da 0.50.4 para a 0.50.5 tira um bloqueio da guarda de versão num arranjo de pastas, sem aviso, e a tabela do PR 1667 diz o contrário. O resto da leva está em ordem.

### A1: alcance e conserto
- Causa: `comparar_com_o_cache_do_projeto` trocou o laço por `raiz` e `raiz.parents` pelas `copias_de_estado(raiz)`. Sem cache nelas, o marcador acima só serve para a mensagem da verificação desligada. O corpo do #1641 diz "sem cache, o comportamento de hoje", e nenhum teste cobre o cache de uma pasta acima; os 41 testes de `tests.test_vd3_sem_marca` passam com o defeito.
- Alcance: raiz do projeto, subpasta, worktree ligada e clone em `.forge/wt` seguem bloqueando. O hook `parecer` avalia a raiz da sessão, então o merge pela sessão do projeto segue coberto. Perde o bloqueio quem roda o `forge-check` com `--raiz` (ou a pasta atual) no repositório de dentro.
- Conserto provado em cópia de scratch: somar às `copias_de_estado(raiz)` a primeira pasta de `(raiz, *raiz.parents)` com `.forge/versao`; o "mais grave" já resolve o marcador falso (A7 dos ataques). Com ele, S1 e S2 bloqueiam e os 41 testes passam. Falta o teste dos dois arranjos e o mutante da linha nova.
- Caminho: PR próprio para a `develop`, com os pareceres da classe; depois `forge-changelog release --anexar 0.50.5`, e aqui só o delta.

### Escopo e marca
- Leva: `git log --first-parent origin/main..origin/develop` dá 29 merges, os 29 PRs do corpo do PR 1667, mais o commit da marca. Lido o diff inteiro contra a main de `bin/`, `hooks/`, `scripts/`, `.github/`, `migrations/`, `stacks/` e dos ADRs.
- `bin/forge-changelog conferir-release`: `ok: changelog.d/ sem fragmentos pendentes`, rc 0. `conferir --base origin/main --branch=homolog`: rc 0. A marca só toca `CHANGELOG.md`, as duas `plugin.json` (0.50.5) e os 29 fragmentos apagados.
- Sem mudança em `tests/config.json`, `tests/catraca.py`, `docs/regras/`, `agents/`, `skills/`, `templates/`, `.githooks/`.

### Interação entre os PRs
- Peças que ninguém aciona ainda: `prova_de_sessao_em_curso` (#1661) não tem chamador, `patch_sem_guarda` (#1651, #1656) só é gravado no cache, `para_espera` está desligada (#1665), e nada grava a fila `.soltar.jsonl`, então o laço do #1642 fica inerte.
- #1641 com #1659: o cache da 0.50.4 vira o aviso "versão não conferida" no dia da atualização, até o doutor consultar de novo. Não bloqueia; é o A1 do review do #1659.
- #1631, #1640 e #1657: `{}` em `versao-nova` sai calado na VD-3. A migração, rodada pelo `forge-upgrade` num projeto com sandbox, põe as duas entradas e a repetição não muda nada.
- #1650: o filtro `alguma_regra_alcanca` só dispensa o laço quando nenhuma âncora nem trecho das regras aparece no caminho, um conjunto que contém tudo o que `casa` e `em_qualquer_lugar` acham; o veredito é o mesmo.
- #1654: a saída 4 do `--rodada` é lida como "sem a vez" pelo mesmo módulo que o hook usa.

## Regras afrouxadas da leva
Lido no diff, não só no rótulo.

- afrouxamento real: sim

| PR | Controle tocado | Rótulo | afrouxamento real | Motivo (lido no diff) |
|---|---|---|---|---|
| #1631 | `bin/forge-init`, `hooks/doutor.py` | não | não | cria os dois arquivos de controle; o `denyWrite` do modelo é patch do dono |
| #1635 | `bin/forge-check` (`pr`, `docs`) | sim | não | aperta o `pr` e o CI (todo documento do diff no estrito); só o pré-voo `--previo` troca a recusa do parecer ilegível por aviso, e o CI e o merge seguem recusando |
| #1639, #1653, #1658, #1664, #1665 | `bin/forge-copia` (espera e `deps --selar`) | não | não | caminho novo, fora do sandbox, com conferência; a espera automática termina desligada |
| #1640, #1656 | `hooks/doutor.py` | não | não | registros novos, sem leitor que solte algo |
| #1641 | `bin/forge-check` (VD-3) | sim | sim | aperta sem marcador, na worktree e no clone da área; perde o bloqueio no repo git dentro do projeto (A1), não declarado; sai da lista com o conserto |
| #1642 | `scripts/jarvis`, `scripts/jarvis-forge` | não | não | passa a rodar a cada 10 min o `--entregues` da 0.50.4 (#1615, ordem do dono de 18/12 14:00); exige os marcadores do #1645 e do #1647 |
| #1645, #1647 | `bin/forge-copia`, `hooks/agentes.py` | não | não | apertam: o autor retomável segura a cópia; disparo e retomada sem a cópia são recusados |
| #1646 | `bin/forge-changelog` | não | não | aperta: escritor único da marca, recusada fora dele |
| #1648, #1655 | `bin/forge-fechar`, `hooks/pesado.py` | não | não | texto do `--dry-run` e nome de função |
| #1650 | `hooks/conformidade.py`, `hooks/_comum.py`, `hooks/parecer.py` | sim | não | só custo; mesmo veredito |
| #1651 | `bin/forge_versoes.py` | não | não | leitura nova e versão só com dígito ASCII |
| #1652 | `.github/workflows/release.yml`, ADR 0021 | sim | não | publica a marca só com as quatro condições; nenhum leitor solta trava com ela |
| #1654 | `hooks/pesado.py` (`--rodada`) | não | não | aperta: sem a vez sai 4, não 0 |
| #1657 | `migrations/0.50.5` | não | não | aperta: só acrescenta ao `denyWrite` |
| #1659 | `bin/forge-check` | sim | não | aperta: silêncio vira aviso |
| #1661 | `bin/forge-check` | sim | não | prova estrita sem chamador |
| #1643, #1644, #1649, #1660, #1662, #1663 | só teste e documento | não | não | nenhuma guarda muda |

A tabela do PR 1667 lista os mesmos 6 rotulados e confere, salvo a linha do #1641 ("não, aperta"), que o A1 desmente. O corpo do #1642 deixou o rótulo a depender da segurança, que o aprovou sem pedi-lo.

### Testes e CI
- `python3 -m unittest tests.test_vd3_sem_marca tests.test_migracao_0_50_5 tests.test_pesos_teto tests.test_changelog tests.test_changelog_guarda` no head: 190 testes, OK.
- ci: 8e91fd51e247d6f048ca93662f72fda4f8cc83d9 verde
  `gh pr checks 1667`: suíte 10/10, instalação, mutação, passos, verificações longas, teto de pulados e catraca em pass; pendente só `bateria (espera parecer)`.
