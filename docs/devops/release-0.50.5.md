---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.5
branch: melhoria/release-0.50.5
commit: 0945e1b581b4ac88f29c022cc7e3df5a874431bc
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-22
---
# Review de devops: release-0.50.5

## Achados
- A1 (recomendado) templates/projeto/.claude/settings.json:39 · projeto novo na 0.50.5 não recebe as duas entradas do denyWrite e, com .forge/versao 0.50.5, não roda a migração; falta o dono aplicar v049-trecho-deny-write.patch, com nova migração para quem nascer antes.
- A2 (recomendado) bin/forge-changelog:40 · CAMINHOS_DE_GUARDA não tem migrations/ nem scripts/: release que só endurece por migração ou atalho poderia sair marcada sem guarda. Incluir antes de algum leitor usar a marca.
- A3 (recomendado) .github/workflows/release.yml:87 · o ruleset de tags cobre só refs/tags/v*; a ref sem-guarda/* pode ser criada, movida ou apagada por quem tem escrita. Propor ao dono estender o ruleset antes de algum leitor usar a marca.
- A4 (recomendado) .github/workflows/release.yml:1 · actionlint e zizmor ausentes na estação; o workflow mudou e só teve a validação de YAML e a leitura. Instalar por scripts/preparar-estacao.sh.

## Detalhes
Aprovado. O A5 do parecer anterior (bloqueante, VD-3 no repositório git dentro do projeto) está fechado pelo PR 1668. Os demais achados são recomendados e seguem com o mesmo número e texto. Lido só o delta de 8e91fd51 a 0945e1b5; o resto do julgamento anterior segue valendo.

- ci: 0945e1b581b4ac88f29c022cc7e3df5a874431bc verde

Lido por `gh pr checks 1667`: suíte 3.12 partes 1 a 10, teto de pulados, mutação (lista e specs do diff), instalação de ponta a ponta, bateria (pareceres, passos, python 3.14, verificações longas) e árvore já provada: todos pass. `bateria (espera parecer)` pendente. Os `skipping` são jobs de push na develop e a cobertura informativa. Vermelhos só `catraca` e `catraca (conferência)`, fora do veredito pelo brief.

### A5 fechado
Sonda: projeto com `.forge/versao`, cache `versao-nova` defasado e um `git init` numa subpasta; chamada de `comparar_com_o_cache_do_projeto` (Python 3.14 da estação).

| Head | Raiz do projeto | Repositório na subpasta |
|---|---|---|
| v0.50.4 | atrasada | atrasada |
| 8e91fd51 (marca anterior) | atrasada | ok |
| 0945e1b5 | atrasada | atrasada |

`tests/test_vd3_sem_marca.py` e `tests/test_migracao_0_50_5.py`: 66 testes, OK. O que o review e a segurança do PR 1668 registram como resíduo (cópia dentro de `.forge/wt` sem cache) já era assim na 0.50.4.

### Delta
- Produção: só `bin/forge-check` (PR 1668). Nada muda em `.github/`, `.githooks/`, `hooks/`, `scripts/`, `migrations/`, `templates/`, `docs/regras/`, `tests/config.json` ou `tests/catraca.py`. Contra `origin/main`, o único workflow do diff segue sendo o `release.yml`; nada em `Dockerfile*`, `compose*` ou IaC.
- Versão 0.50.5 em `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json`; seção 0.50.5 do `CHANGELOG.md` com 32 entradas; `changelog.d/` só com o README; 30 merges de PR na primeira linha de 7f313813f a c304887d.
- Publicação e volta: sem mudança. A volta à 0.50.4 segue por versão nova que reverte, sem migração de dado.

### Catraca vermelha no head
Duas rodadas nasceram no mesmo segundo para o head 0945e1b5. A 51216639983 (id maior) rodou primeiro e passou. A 51216639125 (id menor) rodou depois, na fila da concorrência, viu 1 rodada mais nova e falhou de propósito (`há 1 rodada(s) mais nova(s)`); o `catraca` é a falha do agregador por causa dela. Como ela terminou por último, é o check que vale no head. Não é regra violada nem falha de infraestrutura: é a ordem de fila, que o comentário do `catraca.yml` supõe seguir a ordem dos eventos.

Volta a verde com segurança por um evento novo que gere uma só rodada: o commit deste parecer move o head e dispara a catraca no head novo. Se a corrida se repetir no head final, uma edição do corpo do PR pelo autor cria rodada de id maior, que decide, sem reexecutar nada. Não se reexecuta a rodada 51216639125 (ela seguiria vendo a mais nova).

afrouxamento real: não

O bloqueio que o 1641 tirava sozinho volta com o 1668, na mesma leva. Regras afrouxadas na versão, PRs com o rótulo `afrouxa-regra` posteriores à v0.50.4:

| PR | Regra tocada | Afrouxa contra a 0.50.4? |
|---|---|---|
| 1635 | `forge-check pr`: estrito em cada documento do diff; `--previo` avisa em parecer conferido que o git não lê | não; CI e merge seguem reprovando |
| 1641 | VD-3 acha a prova onde o doutor a grava | sozinho, sim (repositório dentro do projeto); o 1668 devolve |
| 1650 | filtro e cache no hook `conformidade` | não; custo de CPU |
| 1652 | marca `sem-guarda` no `release.yml` | não; sem leitor que libere |
| 1659 | cache de outra versão do plugin avisa | não; silêncio vira aviso |
| 1661 | prova de sessão em curso, sem chamador | não |
| 1668 | VD-3 lê também o cache da primeira pasta marcada | não; devolve o bloqueio |

Fica declarada no corpo do PR uma diferença sem bloqueio perdido: com `.forge/run` inacessível, a 0.50.4 avisava e a 0.50.5 segue calada. A tabela vem dos PRs e pareceres; a saída `rotulados` da catraca, que o `tech-lead` leva ao corpo do PR `homolog` para `main`, pede o token da API e não foi rodada aqui.
