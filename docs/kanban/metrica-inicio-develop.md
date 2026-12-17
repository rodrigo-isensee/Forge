# METRICA-INICIO-DEVELOP: tempo do início à entrada na `develop`, por item

Propósito: especificar a medida que o dono pediu em 16/12 ("meça início→develop por item"), sem código; a implementação vira cartão do `tech-lead`. Público: `tech-lead` (implementa), `agile-coach` (lê nas retrospectivas). Etapa: E1.2576 (v049). Todo número leva a marca de `R-DECISAO`; a linha de base abaixo é `medido` à mão, com os comandos citados. A medida serve ao processo, nunca a um agente ou pessoa.

## 1. Definição
- **Item:** um PR mesclado na `develop` que vem de branch `melhoria/*` (um item do changelog = um fragmento em `changelog.d/`). Fora: PR `homolog`/`main`, release (`release-<versão>` no nome da branch, com ou sem sufixo depois da versão, como `melhoria/v049-release-0500b` e `release-0.49.4-com-1341`; `release-` seguido de palavra é item), back-merge.
- **Início (`t0`):** o que vem primeiro, com a fonte gravada na linha:
  1. `quadro`: primeiro movimento do cartão do item para "Em andamento" em `docs/kanban/historico.md` (o mesmo "primeiro movimento" que `forge-check voltas` usa em `relogios:`). Vale em projeto com quadro.
  2. `commit`: data do autor do primeiro commit da branch, `git log --format=%aI <p1>..<p2> | tail -1` (`p1`/`p2` = pais do merge). Vale no Forge, que não tem `KANBAN.md` nem `historico.md` na própria árvore (o pedido mora em `~/.forge-contrib`), e como reserva quando o cartão não tem movimento.
  Quando as duas existem, a medida usa `quadro` e mostra o `commit` ao lado (a diferença é o tempo de preparo de brief e cópia antes do primeiro commit, dado do D-4).
- **Entrada na `develop` (`t1`):** data do committer do merge do PR (`Merge pull request #N`), a mesma que `forge-contador` usa em `--por-dia`. Squash (`(#N)` no assunto): a data do commit squash, com o primeiro commit lido pelo `gh pr view <N> --json commits`.
- **Medida:** `t1 - t0` em minutos, por item. Item sem `t0` ou sem `t1` é `não medido`, nunca 0.
- Percentis P50 e P85 só com 20 itens ou mais na janela (regra da skill `kanban-metricas`); abaixo disso saem os valores individuais. Nunca média sozinha.

## 2. Onde aparece
- **Proposta:** uma linha por versão no `forge-contador`, que já tem a janela (último `vX.Y.Z` até a `develop`) e a lista de PRs: `inicio-develop: N itens, P50 <m> min, P85 <m> min` (ou, com menos de 20, `valores: <PR>=<m> ...`), com `nao-medidos=K`. A lista por item sai sob `--por-dia` ou nova opção `--inicio`.
- **Complemento:** o `forge-check status` mostra só o item aberto agora, com a idade desde `t0` (`desde <t0>, <m> min`), para o WIP em curso; sem P50.
- Por que o contador e não o status: o contador já conta "itens da versão" e roda sem quadro; o status olha o presente, não a janela.
- Fora de escopo aqui: gravar `t0`/`t1` em arquivo. A medida é recalculada do git e do histórico (fonte única, sem duplicata para divergir).

## 3. Linha de base (`medido` à mão, 16/12)
Comandos: `git log --merges --format='%H %cI %P|%s' <faixa>`, e por merge `git log --format=%aI <p1>..<p2> | tail -1` (script do scratchpad da sessão; `gh` só para conferir). Fonte de `t0`: `commit` em todos (o Forge não tem quadro). Minutos de `t1 - t0`.

Janela da 0.50.0: `v0.49.9..v0.50.0`; da 0.50.1 (ainda sem marca; os 14 fragmentos de `changelog.d/` na `develop` de `bd671ab`): `v0.50.0..origin/develop`.

**0.50.1 (14 itens, menos de 20: valores individuais)**
| PR | Item | Início (1º commit) | Entrada | Min | Commits |
|---|---|---|---|---|---|
| 1550 | repo-codigo-brief-2 | 12-15 23:18 | 12-16 01:12 | 114 | 4 |
| 1540 | promover-frontmatter-leitor | 12-15 16:44 | 12-16 01:12 | 509 | 9 |
| 1545 | ci-reaproveita-entrada-invalida | 12-15 21:39 | 12-16 02:16 | 277 | 4 |
| 1553 | ci-diario-mutantes | 12-16 00:46 | 12-16 02:22 | 96 | 5 |
| 1555 | d3h1-caso-conflito | 12-16 01:15 | 12-16 02:33 | 78 | 5 |
| 1542 | varredura-teste-declarado | 12-15 19:41 | 12-16 02:42 | 421 | 6 |
| 1547 | scratchpad-proprio | 12-15 21:46 | 12-16 02:54 | 308 | 9 |
| 1557 | segundo-plano-p1b | 12-16 03:13 | 12-16 05:02 | 109 | 7 |
| 1556 | copia-atalho-base | 12-16 02:24 | 12-16 09:04 | 400 | 20 |
| 1560 | decisao-negocio-p1 | 12-16 04:11 | 12-16 09:55 | 344 | 12 |
| 1552 | teste-janela-sem-relogio | 12-16 00:28 | 12-16 10:19 | 592 | 9 |
| 1559 | simplifica-briefs-lote1-parecer | 12-16 03:46 | 12-16 11:00 | 434 | 8 |
| 1562 | atualizar-extra-marketplaces | 12-16 07:23 | 12-16 11:00 | 217 | 6 |
| 1561 | auditoria-testes-remocoes | 12-16 03:11 | 12-16 14:20 | 669 | 11 |

Resumo da 0.50.1: mínimo 78, máximo 669, mediana 326 min (só para leitura: n = 14, abaixo dos 20).

**0.50.0 (22 itens, 20 ou mais: P50 e P85 valem)**
| PR | Item | Min | PR | Item | Min |
|---|---|---|---|---|---|
| 1504 | fechar-raiz-pedidos | 512 | 1513 | copia-fechar-enviadas | 118 |
| 1506 | teste-p3-intermitente | 400 | 1532 | pr-slug-mensagem | 70 |
| 1497 | h10-ligacao-voltas | 665 | 1531 | copia-instalar-subpasta | 188 |
| 1509 | perna-mutacao-sem-sufixo | 48 | 1534 | conformidade-atualizar-help | 85 |
| 1501 | pareceres-recalcula | 599 | 1537 | comando-com-pasta-texto | 62 |
| 1505 | decisao-negocio-textos | 556 | 1538 | papel-sem-bash-texto | 59 |
| 1502 | copia-medida-tamanho | 588 | 1536 | selo-escrita-citada | 131 |
| 1499 | placar-duracao | 748 | 1535 | copia-deps-modelo | 138 |
| 1500 | copia-varrer-enviadas | 844 | 1533 | repo-codigo-c1 | 384 |
| 1512 | catraca-volta-exige-publicacao | 82 | 1539 | parecer-quem-grava-texto | 199 |
| 1511 | brief-repo-fora-gerador | 213 | 1541 | fechar-registro-antes-do-ready | 116 |

Resumo da 0.50.0: n = 22, mínimo 48, P50 194, P85 597, máximo 844 min (`statistics.quantiles` inclusivo). Excluído como caso de borda: PR 1551 (branch de 207 commits, volta da `homolog`; ver 4.5), `não medido`.

Leitura (fatos, sem atribuir a ninguém): a mediana subiu de 194 (0.50.0) para 326 min (0.50.1) e o mínimo de 48 para 78; as duas janelas não são comparáveis em P50 (n = 14 contra 22). A comparação formal fica para quando a 0.50.1 fechar com 20 itens ou pelo `forge-placar comparar` sobre as duas janelas.

Ressalvas da linha de base: (a) o `t0` é o primeiro commit, não a entrada em "Em andamento"; o trabalho de brief e cópia antes dele fica fora, então a medida **subestima** o relógio "pronto para fazer → develop"; (b) a data do autor sobrevive a `rebase` e `amend`, então um item reescrito pode ter `t0` mais cedo que o trabalho real; (c) minutos de parede, com a espera de CI e de pareceres dentro, sem separar tempo ativo de espera.

## 4. Casos de borda
1. **Volta (devolvido no review ou QA):** o item continua o mesmo; `t0` não reinicia, `t1` é o merge final. As voltas ficam no `forge-check voltas` (M13), não nesta medida; a linha pode trazer `voltas=n` lido de lá para ler as duas juntas.
2. **Item dividido (uma etapa em dois PRs, cartão pai e partes `<MAE>-P<n>`):** cada PR é um item com o seu `t0`. A mãe com partes não entra na conta (evita contar duas vezes); o total da mãe segue no `forge-check voltas --tempo` (`entrega:`).
3. **Branch reaberta (PR fechado e novo PR da mesma branch):** `t0` = primeiro commit da branch inteira (não do 2º PR), `t1` = merge do PR que entrou; o PR fechado sem merge não é item. Branch renomeada: sem ligação, vale o primeiro commit do novo nome e a marca `t0=reinicio`.
4. **Merge por squash ou rebase:** sem pais do merge; `t0` vem dos commits do PR (`gh pr view`), nunca do commit squash (daria 0 min). Sem acesso ao `gh`, `não medido`.
5. **Branch que traz história alheia** (volta de `homolog`, back-merge, base antiga; ex.: PR 1551, 207 commits, `t0` de 12-14 21:07, 1675 min): o primeiro commit exclusivo da branch é ambíguo. Regra: se o PR tem mais de 50 commits ou contém merge da `homolog`/`main`, a linha sai `não medido` com o motivo.
6. **Cartão sem movimento ou sem `historico.md`:** cai para `commit`; sem os dois, `não medido`.
7. **Item que ainda não chegou na `develop`:** fora do P50; aparece só no `status` como idade em curso.
8. **Relógio e fuso:** tudo em ISO 8601 com fuso, convertido para a mesma zona antes da subtração; `t1 < t0` (relógio ou rebase) vira `não medido`, nunca negativo.
9. **Janela:** a marca `vX.Y.Z` do `homolog` pode ficar fora da linha da `develop` (a 0.50.0 foi marcada num merge da `homolog`); a janela usa a ancestralidade (`^v0.49.9`), conferida contra o número de fragmentos, e diz no resumo se houve divergência (0 fragmentos, logo depois da release, não é divergência).

## 5. Pronto quando (para o cartão de implementação)
- Métrica: `forge-contador` imprime a linha `inicio-develop:` e, com `--inicio`, a lista por item, com a fonte de `t0` em cada linha; sem quadro cai em `commit`.
- Critério de aceite: reproduz à mão os números da seção 3 (0.50.0: n = 22, P50 194, P85 597; 0.50.1: 14 valores) e o PR 1551 sai `não medido`; um teste por caso de borda 1 a 9.
- Hipótese e revisão: anotar em `docs/kanban/melhorias.md` o experimento com revisão numa retrospectiva com 20 itens ou mais na janela, comparando com `forge-placar comparar`.
