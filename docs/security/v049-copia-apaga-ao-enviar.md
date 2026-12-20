---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: 3c442e34af6a06a0c73db481e8816592b82bf234
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 E1.3053, PR 1615 (COPIA-APAGA-AO-ENVIAR, volta 1 por delta)

Delta lido (`forge-check parecer delta`): `f24be112..3c442e34`. No domínio está só `bin/forge-copia`: `pr_mesclado` no `sujeira`, `avaliar` e `conferida`, `PROTOCOLOS`/`SHA40` na fila e no `ramos_vivos`, e o `rmtree` falho, que grava `fica:`. Fora do domínio: `tests/test_forge_copia_varrer.py` e as specs de `tests/mutantes/`. A rodada anterior está no git (`c3d3af5a`). Revisão feita numa cópia própria (`forge-copia --papel security-engineer`, sufixo `-2`).

## Gatilhos
Gatilhos: remoção de pasta, git sobre a cópia que o agente escreve, processo fora do sandbox (o modo roda pelo atalho), afrouxamento de trava.

**Afrouxamento real além do declarado: não.** O delta só aperta. O `--entregues` deixa de chamar o gh e o git com rede, e o commit que só um PR mesclado tem passa a segurar a cópia. O protocolo `file` sai da produção, a fila confere o sha40 e o tipo int, e o `rmtree` falho fica registrado. O `recente` → `entregues` só muda o nome, e os outros modos seguem iguais (`pedido` é None fora do `--entregues`, `bin/forge-copia:1162,1180`). O afrouxamento declarado (sem PR aberto e sem uso de 60 min, ordem do dono 18/12 14:00) continua o único. O rótulo segue fora do PR (lista vazia), e só o dono pode pô-lo.

## Achados
- A6 (bloqueante) bin/forge-copia:598 · explorável: S4 (e S3). O avaliar (:663) roda o status com a config da cópia, fora da sombra e sem --ignore-submodules: o filtro clean de um submódulo (sem corrida) ou o posto após o config_da_copia roda fora do sandbox. Correção: no --entregues, git na cópia só pela sombra, com o gitlink antes

## Sondas
- S1 · tests.test_forge_copia_varrer.Entregues.test_sem_pr_mesclado_nem_gh_na_copia no head 3c442e34 e de novo sem a guarda `and pr_mesclado` (:609) · espera: verde no head, vermelho sem a guarda · obtido: OK; sem a guarda, AssertionError "o --entregues rodou o gh"
- S2 · tests.test_forge_copia_varrer.Entregues.test_config_trocada_depois_da_conferencia_nao_roda_na_copia, no head e sem a guarda (:609) · espera: MARCA ausente no head · obtido: OK; sem a guarda, "um git com rede rodou com a config da cópia"
- S3 · Entregues: clone enviado com arq.txt; logo após o 1º config_da_copia, filter.x.clean=<script que grava MARCA>, .git/info/attributes `* filter=x` e mtime de arq.txt adiantado · espera: MARCA ausente · obtido: MARCA criada, sem GIT_COMMON_DIR (git da cópia, não a sombra)
- S4 · Entregues: clone enviado com submódulo embutido sub/ cujo .git/config tem filter.x.clean=<script> e info/attributes `* filter=x`, sub/a.txt com mtime adiantado; varrer --apagar --entregues · espera: MARCA ausente · obtido: MARCA criada sem corrida; a cópia só fica depois (gitlink)

## Detalhe dos achados
**Estado dos achados anteriores.**
- A1: resolvido. O `--entregues` passa `pr_mesclado=False` ao `avaliar` (`:973`) e às duas `conferida` do `remover` (`:1162,1180`), e o `head_do_pr_mesclado` não roda (`:609`). No modo, todo nome vem da fila (`nomes = sorted(pedidos)`), então `not pedido` equivale a `not entregues`. S1 e S2 repetidas: verdes no head e vermelhas com a guarda retirada, como o teste do commit no meio (`test_commit_durante_a_conferencia_fica_sem_gh`).
- A2: o corte é aceitável. O achado já vinha aberto como `não explorável:`. Exigir que o EACCES segure a cópia a faria ficar sempre para um usuário comum, pelos processos de outro usuário. Ler o `/proc` todo continua obrigatório (o `listdir` falho segura, `:857-858`). Um processo do próprio usuário que fica não legível (não dumpable) só apaga uma cópia limpa, com o HEAD da fila e tudo num ramo vivo: não se perde trabalho e ninguém ganha nada. Resta o texto do desenho ("se não leu o `/proc`, a cópia fica", passo 7), que diverge do código. Cartão ao `software-architect`: alinhar para "o `/proc` ilegível segura; o pid de outro usuário (EACCES) não conta".
- A3: fora, como já estava (cartão ao `software-architect`).
- A4: resolvido em `:133` e `:816`, com o teste `test_head_fora_de_sha40_ou_marca_sem_int_nao_solta`.
- A5: resolvido. `PROTOCOLOS = "https:ssh"` (`:133`, `:825`) e o `file` só entra no teste. `test_ls_remote_so_por_https_ou_ssh` prova que o binário sem a injeção recusa o remoto local.

**A6 (alta; novo, fora do delta, pela regra G1.2 com `explorável: S4`).** Evidência: `bin/forge-copia:973` chama o `avaliar`. Ele monta `g = git BLINDADO -C <cópia>` e roda o `sujeira` com `rede=None` (`:663`). O status sai sem `--ignore-submodules` (`:598`) e lê a config da própria cópia. Só depois o `conferida` passa à sombra e confere o gitlink 160000 (`:1083-1085`). O BLINDADO desliga hook, fsmonitor, lazy fetch e `ext::`, mas não os filtros `clean`/`process` dos atributos. O `config_da_copia` lê só a config da cópia, não a do submódulo embutido.

Caminho: um agente no sandbox, sob injeção, cria na sua cópia um submódulo embutido (`sub/.git` com `filter.x.clean` e `info/attributes`), envia o commit do gitlink e põe a cópia na fila pela entrega. O atalho roda o `varrer --apagar --entregues` fora do sandbox, com o HOME e a credencial do dono. O status desce ao submódulo e roda o comando do filtro (S4, sem corrida). Sem submódulo, a troca da config logo depois do `config_da_copia` dá o mesmo (S3). O modo tirou o `uso_recente`, que vinha antes, e a passada é periódica. É fuga do sandbox; a cópia ficar depois não desfaz o que o comando fez.

Correção mínima: no `--entregues`, nenhum git com a config da cópia além do `config --no-includes --list`. A sujeira e o `enviada` do `avaliar` vão pela `sombra`, com o `ls-files --stage` do gitlink antes e `--ignore-submodules=all`, como já faz o `conferida`. Outra saída: o `avaliar` desse modo só confere o tipo, a branch e o HEAD, e a conferência fica toda no `conferida`. Testes S3 e S4 na classe `Entregues`, com a MARCA. Esforço P. Dono: `tech-lead`.

Fora do PR: o mesmo `avaliar` sem sombra roda no `varrer --seco`, `--apagar` e `--enviadas` e no `limpar`. Ali o `uso_recente` vem antes, mas lê mtimes que o agente controla. Isso já estava no cartão do A1 da rodada anterior, que vale também para os filtros: o git de toda a varredura fora do sandbox, só pela sombra.

**Vermelho provado e suíte:** o CI do head 3c442e34 tem verdes a suíte (10 partes), a bateria, a mutação das specs do diff e a lista das specs. Aqui, a classe `Entregues` (28 testes) passou, e S1 e S2 ficaram vermelhas sem a guarda.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: o `forge-check parecer delta`, a leitura do diff, a classe `Entregues` na cópia própria e as sondas S3 e S4, que herdam a classe num diretório temporário e rodam sem rede. Faltam no ambiente gitleaks, semgrep, osv-scanner, zizmor e actionlint (lacuna; o delta não traz segredo, workflow nem dependência).
