---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: f24be112e63baed6e04a6fb25cf49609bd89e360
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 E1.3053, PR 1615 (COPIA-APAGA-AO-ENVIAR, corte A1)

Escopo: o diff `c59d4c9b..f24be112` (`bin/forge-copia`, classe `Entregues` de `tests/test_forge_copia_varrer.py`, specs de `tests/mutantes/`, fragmento do changelog), contra o desenho `docs/arquitetura/copia-apaga-ao-enviar.md` (E1.2825) e a ordem do dono de 18/12 14:00.

## Gatilhos
Gatilhos: remoção de pasta, git com rede sobre a cópia que o agente escreve, processo fora do sandbox (o modo roda pelo atalho), afrouxamento de trava.

**Afrouxamento real: sim.** Neste caminho (`--entregues`) saem duas travas do `varrer --enviadas`: "sem PR aberto" e "uso há menos de 60 min" (`bin/forge-copia:969`). Fica dentro da ordem do dono de 18/12 14:00: as três guardas que ela manda manter seguem (mudança, commit não enviado e agente vigente; ver as bordas abaixo). Sandbox, `allowWrite`, `excludedCommands` e ADR 0003 não mudam (o diff não toca configuração nem hook). O título traz `[afrouxa-regra: ordem do dono 18/12 14:00]`. O rótulo ainda falta no PR (lista vazia), e só o dono pode pô-lo.

## Achados
- A1 (bloqueante) bin/forge-copia:608 · o --entregues chega ao head_do_pr_mesclado: roda gh e ls-remote NA cópia (config dela, lida de novo depois da lista positiva), fora do sandbox; S1 e S2. Correção: nesse modo, sem PR mesclado (sem gh nem rede na cópia); teste na Entregues
- A2 (recomendado) bin/forge-copia:860 · não explorável: o mesmo usuário lê o /proc dos processos do sandbox. Mesmo assim, o EACCES de um pid conta como "sem uso", contra o desenho ("não leu o /proc, fica"): só ENOENT/ESRCH deviam passar
- A3 (recomendado) bin/forge-copia:1236 · não explorável: a cópia que casa está limpa e no origin. A linha vale 7 dias e o consumidor não a dá por usada: com inode reaproveitado e o mesmo head, solta a cópia nova do revisor. Cartão ao arquiteto (cortes A2 e A3)
- A4 (recomendado) bin/forge-copia:815 · não explorável: o head e o inode têm de casar com os reais. A fila não confere o head sha40 minúsculo nem o tipo int de dev/ino, que o desenho pede (passo 3); dev e ino em float passam (sonda local da rodada)
- A5 (recomendado) bin/forge-copia:823 · não explorável: a config do principal é do dono e protegida. O ls-remote aceita file:, e o desenho diz https:ssh. O include da config do principal só é barrado para a worktree (wt_ok), não para este ls-remote

## Sondas
- S1 · Entregues: worktree w2 com commit local (branch fora do origin) na fila; varrer --apagar --entregues · espera: o gh falso não roda (o próprio teste o exige) · obtido: AssertionError "o --entregues rodou o gh"
- S2 · Entregues: clone com commit só local; config_da_copia passa e, logo depois, a cópia recebe remote.origin.url=<remoto nu local> e remote.origin.uploadpack=<script que cria MARCA> · espera: MARCA ausente · obtido: MARCA criada, rc 0

## Detalhe dos achados
**A1 (alta).** Evidência: `bin/forge-copia:662` (o `avaliar` chama a `sujeira` sem `rede`), `:608` (`rede or g`: o git da própria cópia) e `:568` (o gh com cwd na cópia). Caminho: um agente no sandbox, sob injeção, faz um commit local e deixa um laço que troca a config da cópia (ou o arquivo `.git` da worktree) entre a forma permitida e uma com `remote.origin.uploadpack`. O `config_da_copia` confere uma vez. O `ls-remote` da `sujeira` relê a config e roda o comando dela no processo do atalho, fora do sandbox, com a credencial do dono. O `--entregues` tirou o `uso_recente`, que vinha antes. Com o A3, a passada vira periódica (a cada 10 min). Contraria o próprio desenho: "sem gh" e "nenhum git abre a config da cópia". Correção mínima: o `--entregues` não chama o `head_do_pr_mesclado` em nenhuma das duas conferências (`avaliar` e `conferida`). Nesse modo a branch está viva no origin, e o `enviada()` já decide pelos ramos vivos. Testes: S1 e S2 na classe `Entregues`, com o gh falso e a marca. Esforço P. Dono: `tech-lead`. Fora do delta: o mesmo caminho existe no `varrer --apagar` e no `--enviadas` de hoje, atrás do `uso_recente`, que lê mtimes que o agente controla. Vai em cartão ao `tech-lead`: o git com rede de toda a varredura roda no principal, nunca na cópia.

**A2 (baixa).** O `em_uso` engole o `OSError` de cada pid. A falha de permissão devia segurar a cópia; só "o processo saiu" devia passar. Esforço P. Dono: `tech-lead`.

**A3 (baixa).** Num disco ext4 o inode volta a ser usado. Aqui (XFS), a sonda com cinco `mkdir`/`rm` não repetiu nenhum. A cópia nova do revisor no mesmo head (caso de hoje: instância nova, mesmo nome) pode casar a linha antiga e sair enquanto o agente trabalha, se o `agentes.json` não o tiver vigente. Não se perde trabalho. Correção sugerida para o desenho: o consumidor guarda em `estado()` o `quando` da linha que apagou, e não aceita linha igual ou mais velha para o mesmo nome. Dono: `software-architect`.

**A4 e A5 (informativa).** Vale alinhar o código ao desenho: a lista positiva completa na fila e o protocolo `file` só no teste (o teste pode injetar o protocolo). Dono: `tech-lead`.

**Bordas que a ordem pede (conferidas, seguram):** cópia com mudança, arquivo ignorado, stash e commit só no reflog ficam (`test_mudanca_commit_nao_enviado_e_ignorado_ficam` e sondas da rodada). O commit não enviado fica (o mesmo teste e `test_commit_so_numa_ref_da_worktree_fica`). O agente vigente fica, também o registrado entre o `ls-remote` e o rename, e com o `agentes.json` ilegível (`test_agente_vigente_ou_agentes_ilegivel_fica`, `test_vigente_registrado_depois_da_primeira_leitura_fica`). Processo com cwd na cópia fica (`test_processo_com_cwd_na_copia_fica`). Link: a entrada que é link para uma cópia limpa fica, e o alvo segue intacto (sonda da rodada). A fila que é link ou passa de 64 KiB recusa (`test_fila_que_e_link_ou_grande_recusa_e_nada_sai`). O nome protegido `base` fica. Sandbox e estado por link recusam (`test_no_sandbox_recusa_e_nada_sai`, `test_estado_por_link_ou_no_allowwrite_recusa`).

**Vermelho provado:** o CI do head f24be112 tem verdes a mutação das 6 specs novas `tests/mutantes/v049-copia-apaga-ao-enviar*.json` e das 7 realinhadas, a suíte (10 partes) e a catraca. Aqui, a classe `Entregues` passou: 22 testes, OK.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, a classe `Entregues` rodada na cópia e sondas locais num diretório temporário (herdam a classe, sem rede). Faltam no ambiente: gitleaks, semgrep, osv-scanner, zizmor e actionlint (lacuna; o diff não traz segredo, workflow nem dependência).
