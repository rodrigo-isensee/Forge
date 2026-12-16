---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 5cf7020267433e1fbee3195a1e901284ce1dbdf5
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-selar-repositorio (PR 1558, E1.2524, revalidação)

Gatilhos: controle do Forge (selo do brief), caminho lido de arquivo editável.

ci: `gh pr checks 1558` no head 5cf70202, runs 49762373777 e 49762388579: suíte 1-10/10, mutação (as 4 specs), instalação, bateria (passos, pareceres, verificações longas, python 3.14), teto de pulados e catraca (conferência) em pass; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

Delta lido (`forge-check parecer delta`, 9d2ebc68..5cf70202): no domínio, `bin/forge-check` (`repositorio_do_brief` cruza a linha com o `git -C` do corpo, `avisos_do_repositorio` no hook, `copia_no_sha` no Revisar-sha regravado) e `skills/checagem-do-brief/por-tema.md` (texto coerente com o código). Sondas refeitas no fixture `Base` de `tests/test_selo_repositorio.py`, por script fora do repositório.

Achados anteriores:
- A1: corrigido. `bin/forge-check:11448` reprova a linha que diverge do `git -C` do corpo; S1 refeita dá rc=1.
- A2: corrigido no caminho sem edição (S2 refeita: cabeçalho, sha e sufixo `-parecer-` do corpo iguais ao head novo). A variante com edição continua aberta e virou o A4.
- A3: corrigido. Sem a linha canônica e com `git -C` no corpo, `bin/forge-check:11441` reprova; S3 refeita dá rc=1, e o hook avisa (`avisos_do_repositorio`).

## Achados
- A4 (bloqueante) bin/forge-check:12353 · `copia_no_sha` troca o sha do corpo só quando ele é igual ao Revisar-sha do cabeçalho, e com o cabeçalho igual ao head (`:12335`) nada cruza. Com o Revisar-sha editado, apagado ou só o corpo editado, o selo dá rc=0 e o corpo fica com outro sha (S4, S5, S6).

## Sondas
- S4 · gerar --codigo-em A; commit novo em melhoria/x de A; Revisar-sha do cabeçalho trocado por zeros; brief selar --sem-selar · espera: corpo com o head novo, ou rc=1 · obtido: rc=0, cabeçalho com o head novo, `worktree add` e sufixo `-parecer-` com o sha do gerar
- S5 · gerar --codigo-em A; commit novo em melhoria/x de A; linha Revisar-sha apagada; brief selar --sem-selar · espera: corpo com o head novo, ou rc=1 · obtido: rc=0, cabeçalho com o head novo, corpo com o sha do gerar
- S6 · gerar --codigo-em A; só o sha do `worktree add` do corpo trocado pelo da develop; brief selar --sem-selar · espera: rc=1, divergência cabeçalho×corpo · obtido: rc=0, "campos derivados em dia", corpo com o sha da develop

## Detalhe dos achados
**A4, gravidade baixa.** É a mesma família de A1 e A2 (o cabeçalho e o corpo do brief selado divergem), e quem a explora é o mesmo agente do A1: quem escreve o brief antes do selo (o Jarvis, por erro de modelo ou instrução injetada). O que ganha: o selo diz "em dia" e o revisor cria a cópia num sha diferente do `commit:` que vai gravar no parecer. Com o corpo apontando a develop (S6), o parecer aprova sob o sha do código um commit sem a mudança. O docstring de `copia_no_sha` promete o contrário ("o revisor nunca revisa o commit velho sob o sha novo"). A correção nova deste PR tem como chave o valor do cabeçalho, quando devia ter o sha do corpo.

Correção mínima (P): depois de `corrigir_revisar_sha`, no brief de parecer com `git -C ... worktree add`, ler o sha de 40 e o sufixo `-parecer-<papel>-<sha12>` do corpo e reprovar se algum diferir do Revisar-sha final do cabeçalho, também quando o cabeçalho já estava certo (`:12335`). Outra saída: trocar o sha do corpo lido do próprio corpo, sem depender do valor do cabeçalho. Teste: S4, S5 e S6 como casos. Dono: autor do PR (dev do `forge-check`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Não rodei a suíte, que rodou no CI (linha `ci:` acima). Aqui rodei só as sondas S1 a S6. Ferramentas: leitura do código e git local; nenhuma varredura externa se aplica.
