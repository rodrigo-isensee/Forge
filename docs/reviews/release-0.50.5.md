---
tipo: review
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: d227937d8ce7f087a0b7b69120702bf0dfa37f36
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: release-0.50.5, leva da 0.50.5 contra a main (E2.24, revalidação)

Delta lido: `86350dfc..d227937d`. Fora os pareceres, é uma linha de `tests/test_catraca.py` (PR 1676, E2.23). O resto vem das rodadas anteriores (E2.1, que leu a leva inteira, E2.7, E2.12, em 7658e353, e E2.21, em 86350dfc) e não foi refeito.

## Achados
- A2 (recomendado) bin/forge-upgrade:122 · Projeto que passa à 0.50.5 com o sandbox desligado e depois roda `--ligar-sandbox` fica sem as duas entradas, e a migração não volta (1.ª rodada). Aplicar docs/engineering/v049-trecho-deny-write.patch no modelo resolve este caso e o do projeto novo. Já está com o dono.
- A3 (recomendado) bin/forge-check:13643 · Com `.forge/run` do projeto inacessível, a 0.50.4 dava o aviso "versão não conferida" e a 0.50.5 segue calada: o `lexists` trata o erro de leitura como cache ausente. Nenhum bloqueio se perde. Vem do #1641 e o PR declara. Cartão.

## Sondas
- S1 · `forge-check pr v1` em `<projeto>/app` (outro repo git; atraso provado no projeto; cache de `app` com `ultima` "0.0." e 5000 noves) · espera: "a conferência não vale", como na 0.50.4 · obtido: "a conferência não vale"
- S2 · `forge-check entrega --pedido v1 --branch melhoria/x --etapa codigo` no arranjo da S1 · espera: "a conferência não vale", como na 0.50.4 · obtido: "a conferência não vale"

## Parecer
Aprovado. O delta não muda a conclusão da leva, a tabela das regras afrouxadas nem os recomendados A2 e A3: nenhuma linha de produção, valor esperado, asserção, isenção ou configuração muda.

### Delta da base do CI (E2.24)
- O teste dos rotulados herdava o `GITHUB_BASE_REF` do CI e reprovava só no PR para a main (1674). A chamada passa a variável vazia.
- A reprodução da falha e a prova do conserto estão em `docs/reviews/release-0.50.5-base-main.md`, no mesmo commit.

### Delta dos mutantes (E2.21, em 86350dfc)
- Os três operandos que a catraca da promoção acusou (`bin/forge-check:2925`, `bin/forge-copia:689` e `bin/forge-copia:939`) passam a ter mutante declarado. A R-QA fica atendida, não afrouxada, como o dono decidiu em 2026-12-23.
- A prova de que os mutantes morrem está em `docs/reviews/release-0.50.5-mutantes.md`, no mesmo commit.

### Os dois PRs juntos em `bin/forge-check` (E2.12, em 7658e353)
- O A4 da segurança (cache com conteúdo que levanta erro) não se reproduz mais.
- Não se atrapalham. O #1666 mexe em `cmd_entrega_conferir`, com `recusa_da_gravacao`; o #1670, na leitura dos caches da VD-3. Nenhuma função é mudada pelos dois, e os merges saíram sem conflito.
- Eles se encontram só na ordem: a VD-3 roda antes do subcomando, então a `entrega` com ferramenta atrasada para antes de ler o origin e de gravar. A S2 prova isso.
- As sondas rodaram com o mesmo roteiro, pela linha de comando, em três versões:

| Arranjo | 0.50.4 | 2.ª marca (0945e1b5) | 7658e353 |
|---|---|---|---|
| `pr` no repositório de dentro | bloqueia | bloqueia | bloqueia |
| `pr` no clone da área | bloqueia | bloqueia | bloqueia |
| `pr` com o marcador acima do repositório | bloqueia | bloqueia | bloqueia |
| S1, `pr` com número enorme no cache de dentro | bloqueia | avisa | bloqueia |
| `pr` com número enorme no cache do clone | bloqueia | avisa | bloqueia |
| `pr` com 200000 colchetes no cache de dentro | bloqueia | erro interno | bloqueia |
| `entrega` no repositório de dentro | bloqueia | bloqueia | bloqueia |
| S2, `entrega` com número enorme no cache de dentro | bloqueia | avisa | bloqueia |
| só o cache inválido, sem outra prova | avisa | avisa | avisa |

- O #1666 e o #1670 têm review, QA e segurança aprovados, nos commits e6f68abaf3a299c32ebfc805a41ece4bbde690ce e bfd7d9273d463044109eddf3c2406e2e3ac84a6b. Os recomendados deles ficam nos pareceres próprios.

### Marca (E2.12, em 7658e353)
- Contra a develop em 6de478097591f1fe72a0b03e06677ffea6f1d6ab, a ponta dela na época, o 7658e353 só muda `CHANGELOG.md`, as duas `plugin.json`, os 32 fragmentos apagados e os quatro pareceres da leva. Nenhuma linha de código fora da develop.
- As contagens do corpo do PR 1667 batem: 32 PRs em `git log --first-parent origin/main..6de47809`, os mesmos da lista; 34 entradas na seção 0.50.5; 9 PRs com o rótulo `afrouxa-regra`; 1324 linhas no `teto:`.
- As duas entradas novas do `CHANGELOG.md` descrevem o que o código faz.

## Regras afrouxadas da leva
- afrouxamento real: não

A versão não perde bloqueio que a 0.50.4 dava nos arranjos sondados. Restam avisos que viram silêncio (A3, e marcador ou git ilegível sem prova nos caches lidos, do #1670), declarados no corpo do PR.

| PR | Controle tocado | Rótulo | afrouxamento real | Motivo (lido no diff) |
|---|---|---|---|---|
| #1631 | `bin/forge-init`, `hooks/doutor.py` | não | não | cria os dois arquivos de controle; o `denyWrite` do modelo é patch do dono |
| #1635 | `bin/forge-check` (`pr`, `docs`) | sim | não | aperta o `pr` e o CI; só o pré-voo `--previo` troca a recusa do parecer ilegível por aviso, e o CI e o merge seguem recusando |
| #1639, #1653, #1658, #1664, #1665 | `bin/forge-copia` (espera e `deps --selar`) | não | não | caminho novo, fora do sandbox, com conferência; a espera automática termina desligada |
| #1640, #1656 | `hooks/doutor.py` | não | não | registros novos, sem leitor que solte algo |
| #1641 | `bin/forge-check` (VD-3) | sim | não, com o #1668 e o #1670 | sozinho, sim: tirava o bloqueio no repositório git de dentro e com outro cache inválido; aperta sem marcador, na worktree e no clone da área |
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
| #1666 | `bin/forge-check` (`entrega --pedido`) | sim | não | aperta: só grava com o head na ponta da branch no origin; nenhuma recusa sai |
| #1668 | `bin/forge-check` (VD-3) | sim | não | devolve o bloqueio no repositório de dentro; só soma caches a ler |
| #1670 | `bin/forge-check` (VD-3) | sim | não | devolve o bloqueio com outro cache inválido; o inválido sozinho segue com aviso |
| #1643, #1644, #1649, #1660, #1662, #1663 | só teste e documento | não | não | nenhuma guarda muda |

A tabela do corpo do PR 1667 bate com o diff nas linhas do #1641, #1666, #1668 e #1670, e os nove PRs dela são os nove com o rótulo. A pendência do `denyWrite` do projeto novo, e a do sandbox ligado depois (A2), segue recomendada e declarada lá.

### Testes e CI
- ci: d227937d8ce7f087a0b7b69120702bf0dfa37f36 verde
  Run 51348176559, neste commit: suíte 10/10, instalação, mutação das specs do diff, passos, verificações longas e teto de pulados em success. À mão, só a classe do teste mudado (14 testes, OK também com a base main).

Na rodada E2.21, em 86350dfc: run 51322548151, concluído em success.

Na rodada E2.12, em 7658e353:
- `python3 -m unittest tests.test_vd3_sem_marca tests.test_selo_e_entrega tests.test_changelog tests.test_changelog_guarda`: 436 testes, OK.
- `forge-mutante --conferir --base 0945e1b5`: o trecho de cada spec do diff está no lugar. Os mutantes não foram rodados à mão.
- `forge-changelog conferir-release` e `conferir --base origin/main --branch=homolog`: rc 0.
- CI daquele commit, por `gh pr checks 1667`: suíte 10/10, instalação, mutação, passos, verificações longas e teto de pulados em pass (run 51294149544); catraca em pass (run 51294357291).
