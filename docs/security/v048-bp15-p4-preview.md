---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p4-preview
commit: 61a0d8eb9821d65a1c4aff12e2db7a2a36313805
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048, preview por PR no modelo de CI dos projetos (PR 1115, E14.1181)

1.ª rodada, só o diff contra a develop (base e38e7371). Revisado: `templates/projeto/.github/workflows/ci.yml` (passos "Preview cabe no teto" e "Preview"), `skills/ci-cd/SKILL.md`, `tests/test_modelo_ci.py` (classe `Preview`), `tests/mutantes/v048-bp15-p4-preview.json` e o fragmento do changelog.

- ci: 61a0d8eb9821d65a1c4aff12e2db7a2a36313805 verde

## Gatilhos
Gatilhos: workflow de CI do modelo de projeto (ação de terceiro nova, artefato público, condição de fork).

## O que foi conferido
- PR de fork: o modelo só escuta `pull_request` (`ci.yml:9-13`), sem `pull_request_target`; o passo do teto exige `head.repo.full_name == github.repository` (`ci.yml:76`) e o envio só roda com `steps.teto.outcome == 'success'` (`ci.yml:91`), então fork não sobe artefato. Head de fork apagado dá nome vazio e também não roda. Teste `Preview.test_pr_de_fork_nao_roda`, mutantes M1 e M3.
- Injeção: a variável e o teto entram só por `env:` (`ci.yml:78-80`) e o `run:` não tem `${{ }}`; o `path:` do envio (`ci.yml:95`) é entrada da ação, não shell. `du -sm -- "$PASTA"` corta opção vinda do nome. A variável é do administrador do repositório, não do autor do PR.
- Pasta para fora (`..`, caminho absoluto): só o administrador define a variável; não há caminho de ataque novo. Link simbólico dentro da pasta: ver A1.
- Segredo no artefato: `permissions: contents: read` e checkout com `persist-credentials: false` (`ci.yml:62-67`), o job não referencia `secrets` (teste `test_job_suite_sem_segredo`); a ação, na versão fixada, exclui arquivos ocultos por padrão (`include-hidden-files: false`), então `.env` e `.git` dentro da pasta não sobem.
- Retenção: `retention-days: 2` fixo (`ci.yml:96`, mutante M7); o limite do repositório, se menor, prevalece.
- SHA da ação: `gh api repos/actions/upload-artifact/git/ref/tags/v7.0.2` aponta para o commit cf430e030ddbb5b0abf93d22962f4752f3646cd9 ("prepare v7.0.2 release"), o mesmo de `ci.yml:92`.
- Escopo do controle: o autor de PR do próprio repositório já pode editar o `ci.yml` no PR (o `pull_request` roda o workflow da branch), então teto e retenção protegem contra excesso acidental (`R-CUSTO`), não contra escritor malicioso. É nesse papel que A1 falha.
- Testes: `python3 -m unittest tests.test_modelo_ci` na cópia, 30 testes OK; a suíte inteira, no CI acima (run 46717172143, `success`, headSha 61a0d8eb).

## Achados
- A1 (bloqueante) templates/projeto/.github/workflows/ci.yml:83 · teto contornado por link simbólico: `du -sm` não segue link e a ação de envio segue (followSymbolicLinks: true); pasta que é link, ou com link para as dependências, mede 0 MB e sobe inteira. Correção: `du -sLm --apparent-size -- "$PASTA"` e teste com link.

## Sondas
- S1 · passo "Preview cabe no teto" (ci.yml:82-89) com PASTA=dist, LIMITE_MB=1 e dist/x -> ../grande (5 MB) · espera: rc 1 "acima do teto" · obtido: rc 0 "'dist' tem 0 MB (teto 1 MB)"; `du -sLm dist` = 5
- S2 · o mesmo passo com PASTA=link, link -> grande (5 MB), LIMITE_MB=1 · espera: rc 1 "acima do teto" · obtido: rc 0 "'link' tem 0 MB (teto 1 MB)"

## Detalhe dos achados
A1. Evidência: `ci.yml:83` mede com `du -sm`, que por padrão não segue link simbólico (nem o da linha de comando); a ação fixada em `ci.yml:92` monta a lista de arquivos com `followSymbolicLinks: true` (`src/shared/search.ts` da v7.0.2). Caminho: um build cuja saída contém links (comum em gerenciadores de pacotes que montam dependências por link, ou pasta de saída que é ela mesma um link) passa no teto com 0 MB e envia o conteúdo apontado, sem limite, contra a cota de armazenamento de artefatos do projeto privado (`R-CUSTO`); é defeito provado do controle (S1, S2), não ataque de terceiro. Arquivo esparso também passa medido por blocos (500 MB aparentes medem 0 MB), daí `--apparent-size`. Severidade: média (custo, sem vazamento). Correção mínima: em `ci.yml:83`, `du -sLm --apparent-size -- "$PASTA"` (link em laço faz o `du` falhar, o que fecha o passo); em `tests/test_modelo_ci.py`, um teste em `Preview` que cria pasta com link para 3 MB e teto 1 e espera falha, e um mutante que troque `-sLm` por `-sm`. Esforço: P. Dono: devops-engineer (modelo de CI) com o qa-engineer no teste.

Nota sem achado: em repositório público, o artefato de preview pode ser baixado por qualquer conta logada; o modelo só o liga por variável e só para PR do próprio repositório, o que é coerente com um preview.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: git, `gh` (checks, runs e a API da ação para o SHA e o código de busca de arquivos), bash e `du` para as sondas, `unittest`. Fora do PATH, como lacuna já registrada: o varredor de segredos dedicado e os analisadores de workflow.
