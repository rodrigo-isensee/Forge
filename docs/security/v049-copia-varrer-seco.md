---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-seco
commit: e564db6b4380098787ff1cc9c54c1786ee6f0f8c
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049, varrer --seco (PR 1291, E1.809)

Escopo: `bin/forge-copia` (`principal`, `conferir_entrada`, `varrer`, `main`) e `tests/test_forge_copia_varrer.py` no head e564db6b, contra os ataques A3, A4, A7, A8 e A10 do desenho `docs/arquitetura/limpeza-clones-velhos.md`. CI do head: verde em todos os jobs de suíte, bateria e instalação; só falta o check que espera o parecer.

## Gatilhos
Gatilhos: execução de git em cópia escrita por agente (config e hooks da cópia, A7), remoção e listagem fora do sandbox (A3, A4, A8)

## Achados
- A1 (bloqueante) bin/forge-copia:477 · A7: depois das guardas, o varrer chama avaliar(), cujo git (linha 378) não tem core.hooksPath=/dev/null; o fetch do refs/pull (linha 308) roda o hook .git/hooks/reference-transaction da cópia, sem config nova. Passe o g guardado ao avaliar e teste o hook

## Sondas
- S1 · cópia mesclada com squash (branch remota apagada, gh com `7 false`) e só o arquivo executável `.git/hooks/reference-transaction` que faz `touch <marca>`; `forge-copia varrer --seco` · espera: marca ausente · obtido: marca criada, linha `sairia 'c1'`
- S2 · o mesmo, mais `remote.origin.fetch=+refs/pull/*/head:refs/remotes/origin/pr/*` (chave da lista permitida) · espera: marca ausente · obtido: marca criada

## Detalhe dos achados
**A1.** Evidência: `bin/forge-copia:458` monta o git guardado (`core.hooksPath=/dev/null`, `core.fsmonitor=false`) só para o `git config` da condição 3; `bin/forge-copia:477` chama `avaliar(real, base)`, que refaz o git em `bin/forge-copia:378` só com `core.fsmonitor=` e roda `status`, `rev-list`, `ls-remote` e `fetch` (`bin/forge-copia:308`, via `head_do_pr_mesclado`) na cópia. A lista positiva confere a config, não a pasta `hooks/` do git da cópia.
Caminho de ataque: um agente no sandbox (ou instruído por conteúdo injetado) grava um hook executável no `.git/hooks/` da própria cópia em `~/.forge-contrib/wt/`, pasta que o sandbox libera para escrita. Quando o dono ou o Jarvis roda `forge-copia varrer --seco` fora do sandbox (o "Pronto" do desenho e, na PR-9, a saída do Jarvis), a cópia mesclada com squash e branch remota apagada (o caso comum) chega ao fetch do `refs/pull/<n>/head` e o hook executa com o usuário fora do sandbox. A sonda S1 prova sem tocar a config; o `--seco` também deixa de ser só leitura (o fetch grava objetos e refs).
Severidade: alta (execução de código fora do sandbox, a escalada que o A7 manda barrar).
Correção mínima: o `avaliar` recebe e usa o git guardado do varrer, com `GIT_NO_LAZY_FETCH=1`, `-c core.hooksPath=/dev/null`, `-c core.fsmonitor=false` e `-c protocol.ext.allow=never`, os quatro do A7, em todo git que roda na cópia (inclusive `fora_do_fechamento`, `sujeira` e `head_do_pr_mesclado`); teste no `tests/test_forge_copia_varrer.py` com um hook executável `reference-transaction` (e outro `pre-auto-gc`) numa cópia mesclada, que cai antes da correção. Esforço: P. Dono: tech-lead (autor da E1.800).

Conferido e sem achado no head (com o teste que prova):
- A3: origin normalizado diferente e `commondir` de outro projeto ficam antes do gh (`bin/forge-copia:470` e `:473`; `test_a3_outro_repositorio_fica_sem_rodar_o_gh`).
- A4: `lstat` da entrada e do `.git` antes de qualquer git, link nunca seguido (`bin/forge-copia:449-454`; `test_a4_link_nunca_e_seguido`). Para a PR-4: o `.git` arquivo que aponta para o `.git` do principal passa da condição 2; no `--seco` só cai na sujeira, mas a remoção precisa conferir que a worktree está registrada.
- A7 na condição 3: `git config --no-includes --show-scope --list -z`, só escopos `local` e `worktree`, lista casada inteira (`bin/forge-copia:459-468`); conferi o formato `-z` com chave sem valor e subseção com espaço; `test_a7_config_fora_da_lista_fica_antes_de_qualquer_git`. O furo é só o do A1, depois da guarda.
- A8: `dono-*` e `base` por `fnmatchcase`, o principal pelo caminho real, worktree travada pelo `--porcelain` (`bin/forge-copia:449`, `:456`, `:475`; `test_a8_*`). A vigente fica fora de `wt/` e, por link, cai no A4.
- A10: argv em lista, nome com `repr` e `-` inicial recusado (`bin/forge-copia:445`, `:498`; `test_a10_nome_hostil_sem_shell_e_com_repr`).
- O `--seco` não apaga nem renomeia: `varrer` não chama `apagar` e o modo sem `--seco` é recusado (`bin/forge-copia:522`; `test_varrer_sem_seco_ou_com_destino_e_recusado_e_nada_muda`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `git config` local para conferir o formato `-z` e as sondas S1 e S2 (subclasse do `Varrer` no scratchpad, sem rede, gh falso do próprio teste). Sem varredura de segredos nem de dependências: o diff não toca nenhuma das duas.
