---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 9d2ebc6869433eb084cf27820873c60fa16f1be6
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-selar-repositorio (PR 1558, E1.2494)

Gatilhos: controle do Forge (selo do brief), caminho lido de arquivo editável.

Diff `3274417..9d2ebc6` (`bin/forge-check`, teste e mutantes novos). Foco: o caminho do `Repositório:` do cabeçalho não desvia o selo.

O que segura: controle, worktree do controle, symlink para os dois e caminho relativo reprovam (`repositorio_do_codigo`, `bin/forge-check:11834`, pelo `.git` comum após `realpath`); `..` normaliza para o repositório certo; tag homônima no código não sombreia (`refs/heads/`, `ref_da_branch`); só git de leitura, `--end-of-options`; valor fora da forma de shell reprova. O que não segura: o selo não cruza o cabeçalho com o corpo do brief, e o corpo (`git -C <repo> worktree add ... <sha>`) fica com o repositório e o sha do `gerar`.

## Achados
- A1 (bloqueante) bin/forge-check:11440 · Trocar `Repositório:` por outro repositório válido sela rc=0 com Base-sha e Revisar-sha dele, e o corpo segue com `git -C <original>` e o sha original (S1). Reprovar quando o `git -C` do corpo diverge da linha.
- A2 (bloqueante) bin/forge-check:12317 · Sem edição alguma: a branch anda entre gerar e selar, o selo regrava o Revisar-sha do cabeçalho e deixa o sha velho no `worktree add` e no nome da branch do parecer do corpo (S2). O revisor revisa o commit velho sob o sha novo.
- A3 (recomendado) bin/forge-check:11436 · Grafia variante (`Repositorio:` sem acento) não casa e cai na raiz em silêncio; com branch homônima no controle, sela rc=0 com o sha do controle e o corpo aponta o código (S3). Corpo com `git -C` sem a linha canônica deve reprovar.

## Sondas
- S1 · gerar --codigo-em A (etapa seguranca); trocar `Repositório: A` por B (outro repo, mesma branch); brief selar --sem-selar · espera: rc=1, divergência cabeçalho×corpo · obtido: rc=0, Revisar-sha=head de B, corpo com sha de A
- S2 · gerar --codigo-em A; commit novo em melhoria/x de A; brief selar --sem-selar · espera: cabeçalho e corpo com o head novo, ou reprova · obtido: rc=0, cabeçalho com o head novo, `worktree add` do corpo com o head do gerar
- S3 · gerar --codigo-em A; trocar `Repositório:` por `Repositorio:`; branch melhoria/x também no controle; brief selar --sem-selar · espera: rc=1 · obtido: rc=0, Revisar-sha = sha do controle, corpo com `git -C A`

## Detalhe dos achados
Sondas no próprio fixture do teste novo (`tests/test_selo_repositorio.py`, classe `Base`), script fora do repositório; reproduzem o A1 do QA.

**A1, é explorável? Sim, mas só localmente e com gravidade baixa.** Quem: quem escreve o brief antes do selo, ou seja o Jarvis (erro de modelo ou instrução injetada vinda de conteúdo lido). Remoto, não. O que ganha: o selo existe para que Base-sha e Revisar-sha venham da ferramenta, não do texto. Com a linha editável e sem cruzamento, quem edita o brief escolhe de onde os shas saem. Repositório sem relação: o sha de B não existe em A, o revisor cria a cópia pelo sha do corpo e o `commit:` do parecer não bate com o código, o que aparece adiante. Clone do mesmo projeto: o selo dá "em dia" sem nada a corrigir. Um clone atrasado passado já no `--codigo-em` do gerar dá o mesmo resultado sem edição. Esse risco residual é da escolha do caminho e fica fora deste PR. Correção mínima (P): no `corrigir_derivados`, ler o `git -C <x> worktree add` do corpo e reprovar se `realpath(x)` diferir do repositório da linha. Dono: autor do PR (dev do `forge-check`).

**A2, gravidade média.** Não precisa de atacante: basta um commit do autor entre o `gerar` e o `selar`, o que é comum numa volta. O brief selado manda revisar o sha velho (corpo) e gravar `commit:` com o novo (cabeçalho). É um parecer válido no formato sobre código que ninguém revisou. O caminho é novo neste PR, porque antes o selo reprovava `não calculei`. Correção mínima (P): ao corrigir o Revisar-sha, regravar também o sha e o `-parecer-<papel>-<sha12>` da linha de `linha_da_copia_local` (`bin/forge-check:11850`), ou reprovar a divergência. Um teste: commit em A após o gerar, selar, os três shas iguais. Dono: o mesmo.

**A3, gravidade baixa.** Precisa da linha estragada e de branch homônima no controle. Uma correção do A1 que exija a linha canônica sempre que o corpo tiver `git -C ... worktree add` fecha também este caso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI: o run 49734753570 do head de código está verde (suíte, mutação, instalação), segundo o review. Rodei aqui só as sondas, sem a suíte. Ferramentas: só leitura do código e git local; nenhuma varredura externa se aplica.
