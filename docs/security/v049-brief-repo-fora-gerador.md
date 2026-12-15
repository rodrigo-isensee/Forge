---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-repo-fora-gerador
commit: fd9ba7a11a1e05be4f207981a1719fc6f1fc97df
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2335, PR 1511, 1.ª rodada)

Escopo da etapa: `forge-check brief gerar --codigo-em` (E1.2326) em fd9ba7a1, diff contra a base 265e408f. Olhei o caminho hostil no `--codigo-em`, o atalho, o repositório de controle disfarçado e o comando que o brief monta.

## Gatilhos
Gatilhos: controle do Forge (gerador de brief, texto que vira comando do agente), integridade do portão de parecer (sha revisado)

## Achados

- A1 (bloqueante) bin/forge-check:11838 · Com --codigo-em, o Revisar-sha (e o Base-sha, :11832) sai do repositório de controle, não do código (S1): o parecer grava em commit: um sha que o revisor não leu, e uma branch homônima no controle fixa esse sha sem aviso. Leia os dois no repositório do código.
- A2 (bloqueante) bin/forge-check:11769 · A cópia do parecer sai por --detach <cópia> <branch>, um nome que anda e que uma tag homônima sombreia (S2): o revisor lê o commit da tag, não a branch que o dono envia. O comando deve levar o Revisar-sha (sha40); o do autor, refs/heads/<base>.

## Sondas

- S1 · controle e código com melhoria/x em commits diferentes; brief gerar --destino revisor --etapa review --codigo-em <código> · espera: Revisar-sha = sha de melhoria/x no código · obtido: Revisar-sha = sha de melhoria/x no controle (b44789f7…), o do código é e740b5c9…
- S2 · no código, tag melhoria/x em develop e branch melhoria/x um commit à frente; roda o comando literal do brief `git -C <código> worktree add --detach <cópia> melhoria/x` · espera: HEAD da cópia = a branch · obtido: rc=0, aviso de nome ambíguo, HEAD = commit da tag (develop)

## Detalhe dos achados

- **A1** · evidência: bin/forge-check:11832 (`base_sha_real(raiz, …)`) e :11838 (`sha_a_revisar(raiz, branch)`), ambos com `raiz` = repositório de controle, mesmo com `codigo_em` definido. Caminho: o parecer existe para amarrar o veredito a um sha (AQ-5). Com o código fora, o brief dá ao revisor um Revisar-sha de outro repositório: ou `PREENCHER` (a branch não existe no controle), ou, se existe uma branch com o mesmo nome (os nomes seguem a mesma convenção `melhoria/*` nos dois), o sha errado, sem aviso. O revisor grava esse sha em `commit:` e aprova um código que o sha não identifica. Severidade: média, porque quebra a ligação entre o veredito e o código. Correção mínima: com `codigo_em`, ler `sha_a_revisar` e `base_sha_real` em `codigo_em`, ou recusar a etapa de parecer quando o sha não resolver lá. Teste: a sonda S1 como caso. Esforço: P. Dono: o autor da E1.2326.
- **A2** · evidência: bin/forge-check:11769. `git worktree add --detach <cópia> melhoria/x` resolve o nome pela ordem de refs do git, e a tag vem antes da branch. Caminho: quem escreve tags no repositório do código (contribuidor dele, ou uma busca de tags do remoto) cria uma tag `melhoria/x` num commit inofensivo. O revisor lê esse commit, aprova, e o dono envia a branch com outro conteúdo. Fora a tag, o nome da branch ainda anda entre o brief e a revisão. Severidade: média. Correção mínima: na etapa de parecer, usar o Revisar-sha (sha40, lido como em A1 e validado pela forma `sha`) no lugar do nome: `--detach <cópia> <sha40>`. Isso fecha a sombra e a corrida juntas. Na do autor, `refs/heads/<base>` (ou a ref remota que o fluxo escolher) no lugar de `<base>` solto. Teste: a sonda S2 como caso. Esforço: P. Dono: o autor da E1.2326. Esta correção se junta à do A1 do review (destino do commit do parecer na cópia solta): as duas mexem na mesma linha.

Lido sem achado:
- **Caminho hostil e forma de shell:** `repositorio_do_codigo` (bin/forge-check:11751) aplica `realpath` e depois a forma `raiz`. O valor que vai ao comando começa sempre por `/` (sem injeção de opção) e não leva espaço, crase, `$` nem controle. A cópia passa pela mesma forma, a branch por `check-ref-format` (em `copia_sugerida`), a base pelas escolhas fixas, e o envio por `interpolacao_segura`. Os testes de recusa (relativo, espaço, subpasta, inexistente) cobrem isso.
- **Atalho:** um atalho para o controle é recusado. Um atalho para o código sai com o caminho real, então trocar o atalho depois não muda o comando (sondado).
- **Controle disfarçado:** um `.git` em arquivo `gitdir:` apontando para o `.git` do controle é recusado, assim como um `.git` atalho para ele e uma worktree do controle, pela comparação do `--git-common-dir` (sondado). Um clone independente do controle passa como "de fora". Isso não abre caminho: o envio que o dono faz depois ainda passa pelos hooks e pelo PR.
- **Repositório hostil lido pelo gerador:** os dois `rev-parse` usam o `git()` com GIT_NEUTRO, sem as GIT_* herdadas e com os filtros zerados. A config do repositório de fora não executa nada no gerador.

- ci: fd9ba7a11a1e05be4f207981a1719fc6f1fc97df verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. As sondas rodaram com o git local, em pasta temporária, com o fixture do teste novo. Rodei só o teste novo e as sondas; a suíte inteira fica no CI, que está verde no Revisar-sha (24 checks com sucesso e 5 pulados; `bateria` e `catraca` esperam o parecer e o rótulo).
