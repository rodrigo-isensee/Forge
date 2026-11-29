---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-git-sem-lazy-fetch
commit: 726b8f53721812d42bfbb25110d4a3ba5cd76734
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (git sem lazy fetch, PR #1002, E14.311, 1ª rodada)

Gatilhos: controle que guarda a proteção da cópia contra alias (GIT_NO_LAZY_FETCH), script de preparo da estação que executa o git.

Lido: `scripts/preparar-estacao.sh:501-515` e `:556-564`, `tests/test_preparar_estacao.py`, `tests/mutantes/v048-git-sem-lazy-fetch.json`, o fragmento do changelog. Modos `--container`, `--ferramentas` e `--verificar` intocados (a função só é chamada no preparo completo, `:558`).

CI do head `726b8f53`: em andamento na leitura (`gh pr checks 1002`, só "árvore já provada" concluída); o parecer não afirma CI verde. Sem efeito no veredito: os bloqueantes são de desenho, provados por sonda local.

## Achados
- A1 (bloqueante) scripts/preparar-estacao.sh:511 · a prova não tem controle positivo: qualquer falha do lazy fetch (não só a variável respeitada) aprova. Git que ignora a variável, com protocol.file.allow=never na config global, passa como "respeita" (S3). Falha aberta no guarda.
- A2 (recomendado) scripts/preparar-estacao.sh:507 · os comandos da prova leem a config global e de sistema do usuário: o pre-commit de core.hooksPath global roda no commit descartável (S4), e init.templateDir, url.insteadOf e afins também entram; contradiz "não roda nada da config do usuário".

## Sondas
- S1 · função extraída de :504-515, git 2.43.0 da máquina (com backport) · espera: rc 0 · obtido: rc 0
- S2 · PATH com invólucro do git que faz unset GIT_NO_LAZY_FETCH, config padrão · espera: rc 1 · obtido: rc 1
- S3 · o mesmo invólucro de S2 com GIT_CONFIG_GLOBAL apontando para arquivo com [protocol "file"] allow = never · espera: rc 1 (recusa) · obtido: rc 0 (aprovado como "respeita")
- S4 · git real com GIT_CONFIG_GLOBAL com core.hooksPath para uma pasta com pre-commit que grava um log · espera: nenhum código do usuário roda · obtido: o pre-commit rodou (log gravado), rc 0

## Detalhe dos achados
**A1.** Evidência: `scripts/preparar-estacao.sh:511` conclui "respeita" de `cat-file` falhar com a variável ligada, sem conferir que, sem ela, o mesmo `cat-file` busca o blob. A busca preguiçosa sai sem o `-c protocol.file.allow=always` do clone (`:509`), então herda a config do usuário; `protocol.file.allow=never` é endurecimento comum desde o CVE-2022-39253. Também falharia (e aprovaria) por qualquer outro motivo que derrube a busca. Caminho: estação com git anterior ao backport e essa config passa no preparo; a cópia fica sem a proteção contra alias que o passo diz garantir, e o lazy fetch por https (que a config não bloqueia) segue possível num repositório parcial hostil. Severidade: média (guarda de controle que falha aberta; o pedido declara falha fechada). Correção mínima: dois clones parciais do mesmo repositório de prova e a mesma linha de comando nos dois, `git -c protocol.file.allow=always -C <clone> cat-file -p "$blob"`: no primeiro, **sem** a variável, a leitura tem de ter sucesso (controle positivo; se falhar, a prova é inconclusiva e o passo recusa com rc 1); no segundo, **com** `GIT_NO_LAZY_FETCH=1`, tem de falhar. Teste novo: invólucro em que o `cat-file` falha sempre (com e sem a variável) tem de dar rc 1; o `NOVO` do teste atual sai 128 só com a variável, o que já serve de controle legítimo. Mutante: remover o controle positivo tem de ser morto. Esforço: P. Dono: devops-engineer (autor do PR).

**A2.** Evidência: `scripts/preparar-estacao.sh:507-511`, todos os `git` da função sem isolamento de config; S4 mostra o pre-commit global rodando. Caminho: a config é do próprio usuário (sem atacante externo), mas a config também altera o resultado (A1) e o hook pode falhar o commit (aí recusa, falha fechada, só ruído). Severidade: baixa. Correção mínima: exportar na função `GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1` (com `local`/subshell para não vazar) e passar `--template=` no `git init`; com isso, a correção de A1 fica imune à config. Esforço: P. Dono: devops-engineer.

Demais pontos conferidos sem achado: diretório de `mktemp -d` próprio e apagado (`:506`, `:513`; sem `trap` em sinal, resíduo inofensivo em pasta temporária); nada vai à rede (só `file://` local); mensagem de erro sem dado sensível; `exit 1` antes do passo do gh (teste `test_git_que_ignora_a_variavel_e_recusado_com_o_que_atualizar`); falha ao montar a prova recusa (`ok=1` inicial, teste `test_clone_parcial_que_nao_sai_nao_conta_como_respeito`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e sondas locais com o git da máquina (2.43.0) e invólucro que ignora a variável, em pasta temporária da sessão; shellcheck e gitleaks ficam com o CI do PR.
