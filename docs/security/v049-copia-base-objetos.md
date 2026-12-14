---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-base-objetos
commit: 1f75458474f3e49727858ac4cd7406f4f93db708
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1487, corte C1 do COPIA-LEVE-DISCO, base de objetos fora do sandbox, E1.2152)

1ª rodada, no head 1f754584 (diff `ac9fee9e..1f754584`: `bin/forge-copia:62-69,104-105,775-849,865-879`, `bin/forge-testes`, `tests/test_forge_copia_base.py`, mutantes). O desenho (`docs/arquitetura/copia-leve-disco.md`, Parte 4 e tabela "Ataques antes do código", linhas C1) não teve parecer antes do código; este cobre os ataques do C1 no desenho e no código. CI do head: todos os checks verdes, instalação inclusa (`gh pr checks 1487`); só `bateria (espera parecer)` pendente, que espera este parecer. Teste novo de abuso rodado: `python3 -m unittest tests.test_forge_copia_base`, 15 testes OK.

## Gatilhos
Gatilhos: execução de git fora do sandbox, escrita fora do allowWrite (pasta de estado), dado lido de pasta que o agente escreve (repositório principal)

## Achados
- A1 (bloqueante) bin/forge-copia:839 · o clone da base usa --reference-if-able do principal, que o agente escreve no sandbox; objeto com conteúdo trocado no principal vai à base pelo --dissociate sem conferência de hash (S1). Correção: fsck --full no .novo antes do rename, falha apaga o .novo; ou clone sem --reference.
- A2 (recomendado) bin/forge-copia:805 · a recusa só vê a pasta de estado DENTRO de um allowWrite; um allowWrite dentro dela (ex.: objetos/) passa e o git roda (S2). Conferir as duas direções; ler também .claude/settings.local.json do repositório e o settings.json do usuário.

## Sondas
- S1 · principal com o blob de f.txt trocado por objeto solto de mesmo nome e outro conteúdo; depois o clone de :839 (file:// só na sonda) · espera: base com o conteúdo do remoto ou recusa · obtido: rc 0, base com o conteúdo falso; fsck --full rc 4

## Detalhe dos achados
**Ataques do desenho (C1), conferidos no código e no teste.**
- `XDG_STATE_HOME` dentro do `allowWrite`: recusa rc 2 antes de git (`:804-806`; `test_estado_dentro_do_allow_write_recusa_com_o_motivo`, `test_allow_write_do_repositorio_vale_...`). Lacuna da direção contrária: A2.
- URL fora da lista positiva (`ext::`, `file://`, `git@` com `core.sshCommand`, `ssh://`, `http://`, host parecido, `..`): `URL_DA_BASE.fullmatch` (`:104`, `:801`) antes de qualquer git na URL; a URL vem de `config --file` (sem include). `test_url_fora_da_lista_positiva_recusa_sem_rodar_git` cobre os 10 casos e confirma que o `core.sshCommand` não roda. URL com credencial embutida também cai (o `@` não casa). Redirecionamento do servidor para outro protocolo: barrado por `GIT_ALLOW_PROTOCOL=https` (`:789`), que vale para o redirecionamento.
- `<id>` que colide ou base de outro repositório: `remote.origin.url` da base conferido antes do fetch (`:833-836`; `test_base_de_outro_repositorio_recusa`). Base que é arquivo: a config não lê, recusa.
- Link em `objetos/`, na base ou no `.novo`: `islink` (`:810-812`) e trava com `O_NOFOLLOW` (`:816`); `test_link_na_base_em_objetos_ou_no_novo_recusa_sem_tocar_o_alvo` nos dois modos. A janela entre o `islink` e o uso não é explorável: a pasta de estado fica fora do que o agente escreve (é a barreira de `:804`).
- `--atualizar` no sandbox: `SANDBOX_RUNTIME` recusa rc 2 (`:797`). É defesa em profundidade: o agente que tira a variável cai no próprio sandbox, que não deixa escrever na pasta de estado (o `makedirs`/`open` falha e vira recusa em `:818`).
- Interrupção no primeiro clone: `.novo` apagado com a trava (`:829`), base só pelo rename (`:844`); testes `test_novo_de_uma_criacao_interrompida_sai_na_proxima` e `test_clone_que_falha_ou_estoura_o_teto_...`.
- Git sem configuração global: `env -i`, `AMBIENTE`, `HOME=/dev/null`, `GIT_CONFIG_GLOBAL=/dev/null`, `BLINDADO` (`:787-789`). Confirmo como barreira: nenhum ajudante de credencial, `insteadOf` ou `sshCommand` herdado chega ao git fora do sandbox. Efeito funcional (para o `tech-lead`, não achado): repositório privado sempre dá rc 1 no `--atualizar`, porque não há credencial.

**A1 (alta; latente até o C2, que faz as cópias lerem a base).** Evidência: `bin/forge-copia:839`, `--reference-if-able comum` com `comum` = `.git` do principal, que está no allowWrite (o próprio repositório, `.`). O `--reference` toma os objetos do principal como já presentes, sem baixá-los, e o `--dissociate` os copia para o pacote da base sem recalcular o hash. Caminho de ataque: o agente no sandbox grava no `.git/objects` do principal (ou no `objects/info/alternates` dele) um objeto com o nome de um blob que ele mesmo enviou ao origin e conteúdo outro; o atalho roda `base --atualizar` fora do sandbox; a base, que o desenho põe fora do alcance do agente (Parte 4, item 1), passa a ter o objeto falso, e o fetch seguinte não o corrige (o git acha que já tem). Com o C2, toda cópia daquele repositório lê o falso pelo alternates: review, QA e segurança veem um conteúdo e o CI e o merge, outro, no mesmo sha. A base fica na lista de nunca apagar, então o veneno dura. Prova: S1 (sonda em pasta temporária, sem rede, com os argumentos de `:839`; o remoto é um repositório nu local por `file://`, liberado só na sonda). Correção mínima: depois do clone e da config, `git_fora("--git-dir", novo, "fsck", "--full", "--no-dangling")` antes do `os.rename`; rc diferente de 0 apaga o `.novo` e sai 1 com aviso (na S1, o `fsck --full` acusa o pacote, rc 4). Alternativa mais simples: clone sem `--reference-if-able` (baixa tudo uma vez; o fetch seguinte já é conferido pelo servidor). Teste que cai antes: objeto solto trocado no principal, `--atualizar`, espera sem base e sem `.novo`. Dimensão nova para a tabela de ataques do desenho (`software-architect`): "objeto do principal gravável chega à base pelo --reference". Esforço: P. Dono: `tech-lead`.

**A2 (baixa).** Evidência: `bin/forge-copia:805`, `commonpath([casa, livre]) == livre` só pega a pasta de estado dentro de um allowWrite. Prova (S2, sonda local): repositório com `allowWrite` = `<estado>/forge/objetos` no `.claude/settings.json` e `XDG_STATE_HOME=<estado>` · espera: recusa rc 2 · obtido: rc 1, o git rodou (erro de rede) e `objetos/` foi criada. Caminho: exige uma configuração do sandbox que libere escrita dentro da pasta de estado; o agente não grava os `settings.json` (protegidos), por isso não é bloqueante. O `livres_no_sandbox` (`:775-782`) também não lê `.claude/settings.local.json` do repositório nem o `~/.claude/settings.json`, que também dão allowWrite. Correção mínima: recusar também quando `commonpath([casa, livre]) == casa`, e somar as duas fontes à lista. Esforço: P. Dono: `tech-lead`. Pela `R-SEGURANCA`, volta ao autor antes do merge.

**Requisito para o C3 e o C4 (não é achado deste corte).** O atalho deve rodar o `forge-copia` instalado do plugin vigente, nunca o `bin/` do repositório (que o agente escreve: o `sys.path.insert` de `bin/` e o `import forge_disco` executariam código do agente fora do sandbox), e com `python3 -I` (AR-5); o shebang (`bin/forge-copia:1`) não tem `-I`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `unittest` do teste novo, duas sondas locais em pasta temporária (S1, S2), sem rede externa. Não se aplicam a este diff: `gitleaks` (nenhum segredo no diff lido), `zizmor` e `actionlint` (sem workflow), `osv-scanner` (sem dependência nova).
