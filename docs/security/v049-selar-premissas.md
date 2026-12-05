---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissas
commit: 80edd027529396116bf02f6ff82a009dabbdb5c6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (BRIEF-SELAR-CONFERE-PREMISSAS, PR 1255, E1.636, revalidação)

Gatilhos: controle do Forge (`bin/forge-check`, `brief selar` via `premissas_do_brief`).

- ci: head 80edd027 verde: CI run 47574255557 (suíte 10/10, baterias, instalação) e catraca runs 47574255523 e 47576753351. A catraca da volta 1 (5c3fe66f, run 47571434132) ficou vermelha por R-QA (guardas novas sem mutante, linhas 10355-10366 do log); a volta 2 declarou SP-M8 a SP-M11 (`tests/mutantes/v049-selar-premissas-2.json`), SP-M8 sobre a guarda do A1. Não é de segurança.
- delta lido: `forge-check parecer delta` de 756a3057..80edd027; no domínio só `bin/forge-check` (`PR_NA_PROVA`, `O_QUE_A_ENTREGA_CRIA`, `premissas_do_brief`). Rodado aqui: `tests.test_selo_e_entrega.SelarPremissas` (10 testes, OK) e as sondas abaixo. Suíte e mutantes: CI.

## Achados anteriores
- A1 (bloqueante, Branch crua ao gh): fechado. `bin/forge-check:10321` valida com `branch_de_trabalho_valida` e `bin/forge-check:10324` só chama o gh com a validada; inválida, `aviso:`. A S1 virou `test_branch_que_vira_opcao_do_gh_so_avisa` (o argv não leva a opção); mutante SP-M8.
- A2 (recomendado, não explorável): fechado. `PR_NA_PROVA` (`bin/forge-check:10304`) lê o número depois das opções e na URL `/pull/<n>`; a S2 virou `test_pr_com_opcao_antes_do_numero_ou_url_e_conferido`.

## Delta
- `O_QUE_A_ENTREGA_CRIA` dispensa só o caminho que segue o verbo de criar, não a linha inteira: fica mais estrito. `declarado(c)` sem `removeprefix("./")` só pode reprovar mais. Com Branch inválida, `refs=[]`: o `Entregar` é conferido sem a ref da branch (mais estrito).
- Custo das expressões: `PR_NA_PROVA` com 20 mil opções (`-a `, `--repo `, `-R a `, `-a=b`) e `O_QUE_A_ENTREGA_CRIA` com 20 mil palavras abaixo de 50 ms cada; sem retrocesso catastrófico.

## Achados
- A3 (recomendado) bin/forge-check:1868 · não explorável: `Branch: 9` (ou `#9`) passa no `check-ref-format` e o gh lê como número de PR; a prova `gh pr checks 9` sela. Branch falsa inutiliza o brief (a cópia não chega à branch real); cartão: recusar só dígitos e `#<n>`.
- A4 (recomendado) bin/forge-check:10304 · não explorável: `gh pr checks -R outro/repo 7` e a URL `/pull/7` de outro repositório casam com o PR #7 da branch sem conferir o repositório. Antes do delta nem eram lidos; cartão: comparar o `-R`/URL com o `origin`.

## Detalhe dos achados
A3. Evidência: `branch_de_trabalho_valida` (`bin/forge-check:1860-1869`) aceita nome só de dígitos; `gh pr view <n>` trata `9` e `#9` como número de PR. Sonda local (gh falso que responde ao número): `Branch: 9` com PQ `gh pr checks 9` deu `resultado: selado`, argv `pr view 9 --json number,state,headRefOid`. Caminho: quem escreve o brief teria de falsear a própria `Branch:`, o que desvia a cópia, o envio e o PR do trabalho real; ninguém ganha. Severidade informativa. Correção mínima: em `branch_de_trabalho_valida`, `None` para `re.fullmatch(r"#?\d+", nome)` (vale também para o parecer, E14.60). Esforço P. Dono: autor do controle, por cartão (função anterior ao delta).

A4. Evidência: `PR_NA_PROVA` captura o número depois de `-R <repo>` e na URL de qualquer `github.com/<o>/<r>/pull/<n>`; `premissas_do_brief` compara só o número. Caminho: nenhum ganho realista (antes do delta essas provas nem eram conferidas); é cobertura. Correção: capturar o repositório e, se não for o do `origin`, tratar como PR diferente. Esforço P. Dono: autor da E1.545, por cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, testes do módulo, sondas locais com gh falso e medição de tempo das expressões. Varredura de segredos e de workflows não se aplica (o delta não toca workflow, dependência nem segredo).
