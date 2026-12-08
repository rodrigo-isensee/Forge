---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.49.3
branch: melhoria/v049-marca-0493
commit: 29746b458cbd5d5c36d6cac3e1e47a62ad729725
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: release-0.49.3 (marca da 0.49.3 e leva inteira contra a main, PR 1322, E2.4)

Escopo: `origin/main..e97f0986` (merge-base d46d5fb7, 170 commits, 155 arquivos), os 20 PRs da tabela do PR 1322. Nenhum arquivo em `.github/`. O commit da marca (e97f0986) só toca os 2 `plugin.json` (só `version`), o `CHANGELOG.md` e os 20 fragmentos apagados (`changelog.d/` fica só com o `README.md`). Os controles mudados são `hooks/conformidade.py`, `hooks/agentes.py`, `bin/forge-check` (`promocao`, `etapas_do_proximo`), `bin/forge-abrir-pr`, `bin/forge-fechar` (P2 do `--promover --dry-run`), `bin/forge-copia` (`varrer --apagar`, branch padrão), `bin/forge-testes`, `bin/forge-mutante`, `bin/forge_voltas.py`, `bin/forge_erros.py`, `bin/forge-atualizar` e `scripts/placar-mutacao.py`. Li o diff inteiro de todos. Cada um dos 20 itens tem parecer de segurança aprovado em `docs/security/v049-*.md`.

- ci: 29746b458cbd5d5c36d6cac3e1e47a62ad729725 verde

Gatilhos: hooks (`conformidade`, `agentes`), classe de risco e promoção (`forge-check`), entrega e abertura de PR (`forge-abrir-pr`, `forge-fechar`), remoção de pasta fora do sandbox (`forge-copia varrer --apagar`)

## Revalidação E2.8 (head 20b25f0e, Revisar-sha 29746b45)
Delta lido: `forge-check parecer delta docs/security/release-0.49.3.md`, intervalo e97f0986..20b25f0e sem o que veio da develop: no domínio, nada (`revalida: não`); fora dele, só `CHANGELOG.md`. Por pedido do brief, li também o diff de `bin/forge-copia` que o merge 217b5c7b trouxe (#1321 e #1323, cada um com parecer de segurança `aprovado` e sem achados: `docs/security/v049-copia-nome-nao-utf8.md`, `docs/security/v049-copia-varrer-fd.md`). 29746b45..20b25f0e só soma `docs/reviews/` e `docs/qa/`.

- CI: run CI do 29746b45 `success` (`gh run list`); o do 20b25f0e (só pareceres) estava em curso na hora deste parecer.
- A1 (recomendado, rodada anterior): **fechado** pelo #1323. A pasta das cópias e o `.lixo` abrem por fd com `O_NOFOLLOW` (`bin/forge-copia:581`); o rename vai por `src_dir_fd`/`dst_dir_fd` (`:696`), a volta também (`:705`); o git só confere `dentro` se o caminho dá no inode movido (`mesma`, `:671`, `:698`); o apagar é `rmtree` pelo fd (`:709`). Uma troca depois do `mesma` só faria o git ver outra pasta na área que o próprio sandbox já grava, sem escrita fora dele. Prova: `tests.test_forge_copia.VarrerPorFd` (ataques 1 a 7: troca simples, dupla, cópia limpa plantada, `.lixo` e pasta como link), 7 testes, OK, rodado aqui.
- #1321 não abre nada: `ler` decodifica com `surrogateescape` (`:305`), `gerado` deixa de dar por gerado o nome não UTF-8 (`:354`), o que só segura mais cópias, e a saída sai com `backslashreplace` (`:833`), sem byte cru no terminal.
- Marca: `CHANGELOG.md:31-32` com as duas linhas novas na 0.49.3 (texto de versão), `changelog.d/` só com o `README.md`, os dois `plugin.json` em 0.49.3. Sem `afrouxa-regra` nos dois PRs novos.

## Achados

## Sondas

## Detalhe dos achados
**PRs com o rótulo `afrouxa-regra`.** Conferi no diff que os cinco apertam e nenhum abre caminho novo:
- #1278 (`hooks/conformidade.py:569-571`, `:2412`, `:2415-2420`, `:2438`, `:2446`): o link físico a HEAD, `*_HEAD`, refs e `packed-refs` (também em `worktrees/<n>/`) deixa de ser liberado pela origem do `rev-parse`; o link simbólico segue liberado, como antes. Só restringe. `tests.test_hook_conformidade_furos` rodado aqui: 5 testes, OK.
- #1302 (`bin/forge-check:9364`, `:9370`): `entregue` passa a vir só de `etapa_entregue_na_linha`, e não da palavra solta. Dá menos etapas por entregues, nunca mais.
- #1301 (`bin/forge-abrir-pr:106-119`, `:250`): uma falta nova (conflito com a base). O nome do arquivo vem do git e sai com C0, DEL, C1 e Cf trocados por `?`. Se o git falha, também é falta.
- #1298 (`scripts/placar-mutacao.py`): é só medida. A recusa só é aceita com o prefixo `forge-mutante: ` e a frase exata (A1 fechado no parecer do item). Nenhum portão lê o placar.
- #1308 (`bin/forge-check:1884-1886`): a base perde o prefixo (`BASE_SEM_PREFIXO`, `:1296`, ancorada) antes do mapa e nunca chega ao git. A promoção continua exigindo que o head seja, commit a commit, a ponta de `develop`/`homolog` (`ponta_da_integracao`). Uma branch de trabalho não passa a ser promoção trocando a grafia da base.

**Outros controles.** `hooks/agentes.py:792-793`: o vencido de outra sessão sai sem virar `interrompido`. É estado de fila, não portão, e o agente da sessão segue registrado. `bin/forge-fechar:2112-2120`: o P2 do `--dry-run` roda o `conferir_1c` de verdade, só leitura e sem busca, e recusa mais cedo. `bin/forge-testes`: `NOME_DE_MODULO` aceita `.Classe.teste` só com `[A-Za-z0-9_]`, e um teste que não existe sai como `sem veredito`, nunca como vermelho provado. `bin/forge_erros.py`: a marca de erro passa a exigir início de frase e fica fora de crase. Isso é contagem de retro, não portão. `bin/forge-copia varrer --apagar`: a sombra do GIT_COMMON_DIR, `env -i`, a releitura da lista positiva, o submódulo e `principal_confiavel` seguem como no parecer do item. Não vi caminho para executar filtro ou hook fora do sandbox.

**A1 (baixa, fechado na E2.8 pelo #1323).** Fiz a leitura de novo no head. `real` é o `realpath` lido na conferência da entrada (`:538`). Se a pasta das cópias for trocada por um link para outra pasta do mesmo disco entre a conferência (`:664`) e o rename (`:674`), o processo de fora do sandbox move a pasta de mesmo nome do alvo para o `.lixo`. Se uma segunda troca acontece antes da volta (`:680`), a pasta pode voltar para dentro da área que o sandbox grava. A segunda conferência limita o dano, porque só some de vez uma cópia limpa e enviada. Mas o movimento em si é uma escrita fora do alcance do sandbox, então não marco o achado como não explorável. Não sondei (postura defensiva). O parecer do item já dizia que esse achado voltava antes do merge, e ele entrou na develop aberto. Correção mínima: abrir a pasta das cópias por fd uma vez e usar `src_dir_fd` no rename de `:674`, e o mesmo fd na conferência de `dentro` e na volta. Esforço P. Dono: `tech-lead`. Pela `R-SEGURANCA`, a correção é feita antes do merge na main ou vira risco aceito pelo dono (`R-DECISAO`).

**Recomendações dos itens.**
- Fechadas no head: A1, A2 e A3 de `v049-mutante-cobertura-texto` (fechadas no PR 1311) e A1 de `v049-placar-recusa-folga` e de `v049-abrir-pr-conflito`.
- Cartões com `não explorável:`: A1 de `v049-mutante-id-repetido`.
- Cartões de review e QA, sem efeito de segurança: A1 a A5 do review de `v049-copia-varrer-apagar`, que falham fechados (o A2 dele já está coberto pela sobra `fica-*`, `:682`, que o `terminar_lixo` nunca apaga), e A2 do QA de `v049-voltas-historico`. O `O_NOFOLLOW` só no último componente é medida de voltas, não portão, e o sha256 do selo limita o efeito.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff `origin/main..e97f0986` e um teste afetado (`tests.test_hook_conformidade_furos`), sem suíte nem mutação local. A suíte vale pelo CI do PR 1322: suíte 10/10, instalação, bateria, catraca e teto de pulados todos `pass`. O único pendente é `bateria (espera parecer)`, que espera este parecer. gitleaks, osv-scanner, semgrep, zizmor e actionlint estão fora do PATH (lacuna registrada). A leva não toca workflow nem dependência, e as linhas novas do `CHANGELOG.md` e dos manifestos são texto de versão.
