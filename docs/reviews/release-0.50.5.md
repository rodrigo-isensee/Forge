---
tipo: review
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 0945e1b581b4ac88f29c022cc7e3df5a874431bc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: release-0.50.5, leva da 0.50.5 contra a main (E2.7, revalidação)

Delta lido: `8e91fd51..0945e1b5`, o merge do PR 1668 e o fragmento dele anexado à marca. O resto vem da 1.ª rodada (E2.1, head 8e91fd51e247d6f048ca93662f72fda4f8cc83d9, reprovado pelo A1), que leu a leva inteira contra a main e não foi refeita.

## Achados
- A2 (recomendado) bin/forge-upgrade:122 · Projeto que passa à 0.50.5 com o sandbox desligado e depois roda `--ligar-sandbox` fica sem as duas entradas, e a migração não volta (S3, 1.ª rodada). Aplicar docs/engineering/v049-trecho-deny-write.patch no modelo resolve este caso e o do projeto novo. Já está com o dono.
- A3 (recomendado) bin/forge-check:13624 · Com `.forge/run` do projeto inacessível, a 0.50.4 dava o aviso "versão não conferida" e a 0.50.5 segue calada: o `lexists` trata o erro de leitura como cache ausente. Nenhum bloqueio se perde. Vem do #1641 e o PR declara. Cartão.

## Sondas
- S1 · `forge-check pr v1 --raiz <projeto>/app` (`app` é outro repo git, cache do projeto com atraso provado) · espera: rc 1 com "atrás do repositório; a conferência não vale", como na 0.50.4 · obtido: rc 1 com essa mensagem
- S2 · `avaliar_versao` com `.forge` numa pasta acima do repo git e atraso provado · espera: bloqueio, como na 0.50.4 · obtido: bloqueio

## Parecer
Aprovado. O A1, único bloqueante, está fechado, e o delta não traz bloqueante novo. A2 e A3 são recomendados.

### A1: fechado
- `bin/forge-check:13622`: a primeira pasta com `.forge/versao`, do repositório para cima, soma às `copias_de_estado`, e o mais grave decide. É o conserto pedido na 1.ª rodada, com a procura parando no primeiro marcador.
- As sondas rodaram com o mesmo roteiro em três versões, com `is_file` na regra do Python 3.12 (a do CI) nas chamadas de `avaliar_versao`; a S1 roda o comando de verdade:

| Arranjo | 0.50.4 | 1.ª marca (8e91fd51) | este head |
|---|---|---|---|
| S1, comando no repositório de dentro | bloqueia | não acusa o atraso | bloqueia |
| S2, marcador acima do repositório | bloqueia | segue calada | bloqueia |
| subpasta do repositório de dentro | bloqueia | segue calada | bloqueia |
| raiz do projeto | bloqueia | bloqueia | bloqueia |
| worktree em `.forge/wt` | bloqueia | bloqueia | bloqueia |
| `.forge/run` inacessível (A3) | avisa | segue calada | segue calada |

- A worktree da sonda não tem marcador próprio; com ele, a 0.50.4 seguia calada, como diz a grade do #1668.
- As duas trocas de `is_file` por `arquivo_existe` (linhas 2925 e 13633) só agem quando a leitura levanta erro, e impedem que ele descarte a prova de outro cache. Os três pareceres do #1668, aprovados em ea38145f60e41e61e61de871b1b49d87c5880f8e, chegam ao mesmo.
- Testes e mutantes que a 1.ª rodada pediu: 12 testes novos em `tests/test_vd3_sem_marca.py` e 8 mutantes em `tests/mutantes/v049-vd3-repo-aninhado.json`.

### Marca
- Contra a develop em c304887d06ba6010169b8d7e656938f5633d3d88, que segue a ponta dela, o head só muda `CHANGELOG.md`, as duas `plugin.json`, os 30 fragmentos apagados e os quatro pareceres da leva. Nenhuma linha de código fora da develop.
- `git log --first-parent origin/main..c304887d` traz os 30 PRs que o corpo do PR 1667 lista. A seção 0.50.5 tem 32 entradas, e a do #1668 descreve o que o código faz.
- `bin/forge-changelog conferir-release` e `conferir --base origin/main --branch=homolog`: rc 0.

## Regras afrouxadas da leva
- afrouxamento real: não

A 1.ª rodada disse sim só pelo #1641; com o #1668 na mesma leva, a versão não perde bloqueio que a 0.50.4 dava nos arranjos sondados. O A3 é um aviso a menos, não um bloqueio.

| PR | Controle tocado | Rótulo | afrouxamento real | Motivo (lido no diff) |
|---|---|---|---|---|
| #1631 | `bin/forge-init`, `hooks/doutor.py` | não | não | cria os dois arquivos de controle; o `denyWrite` do modelo é patch do dono |
| #1635 | `bin/forge-check` (`pr`, `docs`) | sim | não | aperta o `pr` e o CI; só o pré-voo `--previo` troca a recusa do parecer ilegível por aviso, e o CI e o merge seguem recusando |
| #1639, #1653, #1658, #1664, #1665 | `bin/forge-copia` (espera e `deps --selar`) | não | não | caminho novo, fora do sandbox, com conferência; a espera automática termina desligada |
| #1640, #1656 | `hooks/doutor.py` | não | não | registros novos, sem leitor que solte algo |
| #1641 | `bin/forge-check` (VD-3) | sim | não, com o #1668 | sozinho, sim: tirava o bloqueio no repositório git de dentro (A1); aperta sem marcador, na worktree e no clone da área |
| #1642 | `scripts/jarvis`, `scripts/jarvis-forge` | não | não | passa a rodar a cada 10 min o `--entregues` da 0.50.4; exige os marcadores do #1645 e do #1647 |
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
| #1668 | `bin/forge-check` (VD-3) | sim | não | devolve o bloqueio da 0.50.4 (A1); só soma caches a ler |
| #1643, #1644, #1649, #1660, #1662, #1663 | só teste e documento | não | não | nenhuma guarda muda |

A tabela do corpo do PR 1667 bate com o diff: os sete PRs com o rótulo são os sete da tabela, a linha do #1641 diz o que ele tirava sozinho e onde aperta, e a do #1668 diz que devolve o bloqueio. A pendência do `denyWrite` do projeto novo e a do sandbox ligado depois (A2) estão declaradas lá.

### Testes e CI
- `python3 -m unittest tests.test_vd3_sem_marca tests.test_changelog tests.test_changelog_guarda` no head: 187 testes, OK.
- ci: 0945e1b581b4ac88f29c022cc7e3df5a874431bc verde
  `gh pr checks 1667`: suíte 10/10, instalação, mutação, passos, verificações longas e teto de pulados em pass (run 51216639846). A catraca tem duas rodadas neste head: a 51216639983 passou; a 51216639125 falhou só porque "há 1 rodada(s) mais nova(s) da catraca neste head; esta não decide" (lido no log).
