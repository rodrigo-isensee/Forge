---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-enviadas
commit: ae59b7f13c4f11c48b2e7901bb9db213d397a3a9
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (PR 1500, varrer --enviadas, E1.2330)

- ci: ae59b7f13c4f11c48b2e7901bb9db213d397a3a9 verde

1.ª rodada sobre o diff c54867d7..ae59b7f1 (`bin/forge-copia`, testes e specs de mutação). CI do Revisar-sha: todos os checks concluídos e verdes, instalação e mutação inclusas (`gh pr checks 1500`); só `bateria (espera parecer)` pendente, à espera dos pareceres. Rodei à mão a classe `Enviadas` de `tests/test_forge_copia_varrer.py` com três sondas minhas por cima (29 testes, OK) e conferi a correção proposta num repositório descartável.

## Gatilhos
Gatilhos: remoção de pasta fora do sandbox, git sobre cópia que o agente escreve, rede e credencial do dono (ls-remote e gh), registro de estado fora do sandbox

## Achados
- A1 (bloqueante) bin/forge-copia:526 · no clone, o critério só olha HEAD, --branches e o reflog do HEAD: commit guardado só por tag local (ou nota, ou outra ref fora de refs/remotes) com a ref remota velha passa no sujeira e no enviada e a cópia é apagada (S1).

## Sondas
- S1 · clone c-tag; commit-tree com tag local, push a refs/heads/velho, fetch, branch velho apagada no origin; varrer --enviadas --seco · espera: fica 'c-tag': commit fora dos ramos vivos do origin · obtido: sairia 'c-tag': enviada: limpa, sem PR aberto e com tudo num ramo vivo do origin

## Detalhe dos achados
**A1 (média), cópia com trabalho não enviado.** Evidência: `bin/forge-copia:526-527` monta o lado positivo do `rev-list` com `HEAD`, `--branches` (só no clone) e o reflog do HEAD. O `sujeira` (`:401`) cobre `--all --reflog`, mas contra `--remotes`, que inclui a ref remota velha; o contrato do próprio código (`:62-63`, "a ref remota velha da cópia ... não conta") fica furado para tudo o que não é branch nem HEAD. Caminho: o agente ou o dono guarda um commit por tag local (ou `refs/notes/*`, ou ref própria) que já esteve num ramo do origin depois apagado (branch de rascunho, PR fechado); a cópia não tem `fetch --prune`. O `varrer --enviadas --apagar` a solta e o commit some (só existia nela). Não há atacante: é perda de dado local, dentro do objetivo da etapa (cópia com trabalho não enviado), por isso bloqueia. Reproduzido pela S1 (sonda sobre a classe `Enviadas`, no Revisar-sha). Correção mínima, no clone: trocar `--branches` por `--exclude=refs/remotes/* --all` (todas as refs locais: branches, tags, notas, refs próprias e HEAD), mantendo o reflog do HEAD; na worktree segue só HEAD e o reflog dela. Conferido em repositório descartável: com tag local num commit só da ref remota velha, o `rev-list` atual devolve 0 commits e o corrigido devolve 1. Teste: a S1 como caso da classe `Enviadas` (tag e nota). Esforço: P. Dono: autor do PR (`tech-lead` conduz).

**O que conferi e segura (sem achado).**
- Caminho hostil e atalho: nome com `-`, nomes protegidos (`dono-*`, `base`), link simbólico na entrada ou no `.git` (`conferir_entrada`, `:613-622`) seguem antes do novo critério; sonda própria com link para uma cópia válida: `fica 'c-link': é link simbólico`. O registro `limpeza.jsonl` abre com `O_NOFOLLOW` e `0o600` (`:537-538`) e o caminho vai por `json.dumps` (nova linha no nome não quebra o arquivo); o teste `test_sem_gravar_o_registro_nada_sai` prova o link e a pasta no lugar do registro.
- Cópia de outro dono: origin diferente fica (sonda própria: `fica 'c-outro': outro repositório`), worktree de outro commondir fica, agente vigente fica (`:641`, igual com `--enviadas`), `promocao*` fica (`:521-522`), PR aberto pela branch, pelo HEAD ou pelo nome fica (`:523-524`).
- Config da cópia: na 2.ª conferência o `enviada` roda pelo git da sombra (`:754`), sem abrir a config nem o `info/` da cópia; na 1.ª, depois da lista positiva (`config_da_copia`). `ls-remote` e `gh` rodam no principal, com `GIT_TERMINAL_PROMPT=0`; `ler` lê só o stdout, então mensagem de erro não vira argumento do `rev-list`.
- Falha segura: `ls-remote` ou `gh` falho, ou saída do gh fora do formato, aborta antes de tudo (`:809-811`); `log -g` ou `rev-list` falho faz a cópia ficar (`:528`); origin sem ramo vivo deixa `--not` vazio e segura toda cópia; o sha vivo ausente na cópia é ignorado só do lado negativo, o que não solta nada. O `--limit 1000` do gh não abre caminho: a prova de envio vem do ls-remote.
- Janela: a conferência de novo, depois do rename, pela sombra, recalcula o critério (`:789`) e o registro só é gravado sem sujeira (`:790-791`).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, a classe `Enviadas` com três sondas, `rev-list` em repositório descartável. Lacuna: gitleaks, zizmor, actionlint, semgrep e osv-scanner fora do PATH (não instalo, `R-CUSTO`); o diff não toca workflow nem dependência.
