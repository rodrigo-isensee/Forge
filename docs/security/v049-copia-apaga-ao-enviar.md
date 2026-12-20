---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: b7217afc24a664f6ca744a600c53af38d3a02efd
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 E1.3053, PR 1615 (COPIA-APAGA-AO-ENVIAR, volta 2 por delta)

Delta lido (`forge-check parecer delta`): `3c442e34..b7217afc`. No domínio está só `bin/forge-copia`. O `avaliar` ganha o ramo `comum` (o `--entregues`), que lê o HEAD e chama o `conferida` pela sombra (`:654-662`). O `conferir_entrada` passa o `comum` (`:982`), e o desfecho do `rmtree` falho vira `falhou:` (`:1206`). Fora do domínio ficam `tests/test_forge_copia_varrer.py` e as specs 7 e 8 de `tests/mutantes/`. A rodada anterior está no git (`6bea848d`). Revisão feita numa cópia própria (`forge-copia --papel security-engineer`, sufixo `-3`).

## Gatilhos
Gatilhos: remoção de pasta, git sobre a cópia que o agente escreve, processo fora do sandbox (o modo roda pelo atalho), afrouxamento de trava.

**Afrouxamento real além do declarado: não.** O delta só aperta: no `--entregues`, o `avaliar` deixa de rodar git com a config da cópia. O ramo `comum` pula o `rev-parse --show-toplevel`, mas a sombra fixa o `GIT_WORK_TREE` e o `GIT_DIR` na pasta que o `conferir_entrada` já conferiu (`.git` sem link). O `fora_do_fechamento` e o `fim_do_item` já não rodavam com `env`. O `fica:` virou `falhou:` só no rótulo do log, e nenhum código lê esse campo. O afrouxamento declarado (sem PR aberto e sem uso de 60 min, ordem do dono 18/12 14:00) segue o único. O rótulo segue fora do PR (lista vazia).

**`rev-parse --git-common-dir` no `conferir_entrada` (`:975`) fora da sombra: aceito.** O `rev-parse` não lê índice nem atributos e não roda filtro, pager, editor, credencial nem hook. O BLINDADO tira o fsmonitor. A config passou antes pela lista positiva do `config_da_copia`, e a sombra confere o gitdir de novo. S6 trocou 13 chaves que executam comando, mais os atributos de filtro, e nada rodou.

## Achados
- A6 (bloqueante) bin/forge-copia:598 · explorável: S5. Correção parcial: no avaliar do --entregues, o conferida roda com rede=None, e o status da sombra sai sem --ignore-submodules=all. O gitlink posto entre o ls-files (:1092) e o status roda o filtro do submódulo fora do sandbox. Correção: --ignore-submodules=all sempre na sombra

## Sondas
- S5 · classe Entregues, gancho em `ler`: logo após o `ls-files --stage` do conferida, `git add sub` (repo embutido com filter.x.clean=<script MARCA> e info/attributes `* filter=x`) e mtime de sub/a.txt adiantado · espera: MARCA ausente · obtido: MARCA criada (comum=nenhum)

## Detalhe dos achados
**Estado dos achados anteriores.**
- A1, A4, A5: resolvidos (volta 1), e o delta não os toca.
- A2 e A3: como na volta 1 (cartões ao `software-architect`).
- A6: corrigido em parte. S3 e S4, repetidas no head `b7217afc`, ficaram com a MARCA ausente. S3 fica pela releitura da lista positiva no `conferida`, e S4 pelo gitlink 160000 no índice. Os testes `test_filtro_posto_depois_da_conferencia_nao_roda` e `test_submodulo_com_filtro_fica_sem_rodar_o_filtro` cobrem as duas. Resta a corrida S5.

**A6, o que falta (alta).** Evidência: o `avaliar` chama `conferida(..., None, env, False)` (`:661`). Com `rede=None`, o status do `sujeira` sai sem `--ignore-submodules=all` (`:598`). O `ls-files --stage` (`:1092`) e o status são dois processos, e o índice entre eles é do agente. Caminho: um agente no sandbox, sob injeção, deixa um processo que alterna o índice com e sem o gitlink de um repo embutido, que tem o seu `filter.x.clean`. O atalho roda a varredura periódica fora do sandbox, e a tentativa que cai na janela faz o status descer ao submódulo. O filtro roda com o HOME do dono (S5, MARCA sem `GIT_COMMON_DIR`). O `/proc` (`em_uso`) só é lido no `remover`, depois do avaliar. No `remover`, o `rede` não é vazio e a flag vai junto, por isso a corrida fica só no `avaliar`.

Correção mínima: no `sujeira`, `--ignore-submodules=all` sempre que o git é a sombra (ou seja, sempre que vem do `conferida`), não só com `rede`. O gitlink posto depois continua a segurar a cópia: o `ls-files` do `conferida` do `remover` o vê antes do rename. Conferido numa cópia do binário com a flag fixa: S5 deu MARCA ausente. Teste: S5 na classe `Entregues`, com o gancho em `ler`. Esforço P. Dono: `tech-lead`.

**Vermelho provado e suíte:** a classe `Entregues` (31 testes, mais a sonda) passou na cópia própria. No CI do head `b7217afc`, a mutação das specs do diff está verde, mas as partes 3 e 4 da suíte e a `bateria` estão vermelhas. As falhas são `test_forge.ConferirBrief` (a develop andou no meio do run) e `test_volta_por_delta.PqDeMerge` (gh sem rede), fora do domínio deste PR. Têm de ficar verdes de novo antes do merge.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: `forge-check parecer delta`, leitura do diff, a classe `Entregues` na cópia própria, as sondas S3, S4 e S5 (herdam a classe num diretório temporário, sem rede) e S6 (worktree local com a config hostil). Faltam no ambiente gitleaks, semgrep, osv-scanner, zizmor e actionlint (lacuna; o delta não traz segredo, workflow nem dependência).
