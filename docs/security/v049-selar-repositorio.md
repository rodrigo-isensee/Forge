---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: 6af084272818d8fb7da9ab6f02ff1097c25c4fa8
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049-selar-repositorio (PR 1558, E1.2556, revalidação)

Gatilhos: controle do Forge (selo do brief), caminho lido de arquivo editável.

- ci: 6af084272818d8fb7da9ab6f02ff1097c25c4fa8 vermelho

`gh pr checks 1558` no head 6af08427, run 49820807291: `suíte (python 3.12, parte 6/10)` e `mutação (specs do diff)` de `tests/mutantes/v049-selar-repositorio-4.json` em fail (spec com o `de` fora da fonte atual, no teste `test_forge_mutante` que confere todas as specs); `bateria` em fail; o resto em pass. Fora do meu domínio (spec de mutante): fica com o autor, mas o CI vermelho já impede aprovar.

Delta lido (`forge-check parecer delta`, 3170880d..6af08427): no domínio, só `bin/forge-check` (`copia_fora_do_sha` passa a exigir `fullmatch` da linha inteira contra `molde_da_copia_do_parecer`, montado de `linha_da_copia_local` com a branch, o papel e o Revisar-sha do cabeçalho; o `git -C` literal do `Repositório:`). Sondas por script fora do repositório sobre o fixture `Base` de `tests/test_selo_repositorio.py`, etapa `seguranca`.

Achados anteriores:
- A6: corrigido. S10, S11, S12 e o sufixo `-parecer-` apagado dão rc=1 com "diverge do Revisar-sha"; dois espaços entre tokens e tab antes do sha também reprovam.
- A5: segue fechado (S7, S8, S9 refeitas: rc=1, "diverge do Revisar-sha").
- A2 do review (linha reescrita): rc=1 ("o corpo não tem a linha da cópia do parecer"). S1 (outro `Repositório:`) e `git -C` diferente: rc=1 ("`Repositório:` diverge do `git -C`"). S4 (Revisar-sha zerado com a branch que anda): rc=1.
- Legítimos: brief sem edição dá rc=0; S2 (a branch anda sem edição) dá rc=0 e o corpo segue o head novo, sem o sha velho.

## Achados
- A7 (bloqueante) bin/forge-check:12379 · explorável: S13. A cópia do molde é `[^\s`]+`, que aceita metacaractere de shell. Cópia `<caminho>;#` passa com rc=0 e o `#` apaga o Revisar-sha: o git cria a branch do parecer no HEAD do código (a develop). `$(...)` também passa e executa (S14).

## Sondas
- S13 · gerar --codigo-em A; nas duas ocorrências da cópia, `<cópia>` trocado por `<cópia>;#`; brief selar --sem-selar; depois o comando da linha no shell · espera: rc=1 · obtido: rc=0 "campos derivados em dia"; branch do parecer criada no sha da develop, não no Revisar-sha
- S14 · gerar --codigo-em A; cópia trocada por `<cópia>$(git${IFS}-C${IFS}A${IFS}rev-parse${IFS}develop)` nas duas ocorrências; brief selar --sem-selar · espera: rc=1 · obtido: rc=0 "campos derivados em dia"; o shell executa a substituição

## Detalhe dos achados
**A7, gravidade baixa.** Mesmo agente e mesmo ganho do A5 e do A6: quem escreve o brief antes do selo (o Jarvis, por erro de modelo ou instrução injetada) muda o que o comando da cópia faz e o selo diz "em dia". O `fullmatch` fixou tudo menos a cópia, e a cópia é o único trecho livre: com `;#` o resto da linha, sha incluso, vira comentário, e o revisor revisa a develop sob o Revisar-sha (S13); com `$(...)`, qualquer comando sem espaço roda no shell do revisor (S14). A geração já recusa cópia fora da forma (`valor_de_shell_seguro("raiz", ...)`, em `montar_brief`), e a conferência não usa a mesma forma. O mesmo vale para o `\S+` do `git -C` quando o cabeçalho não tem `Repositório:` (`:12378`).

Correção mínima (P): em `molde_da_copia_do_parecer`, trocar `[^\s`]+` da cópia e o `\S+` do `git -C` pela forma de `FORMA_DE_SHELL["raiz"]`; ou, após o `fullmatch`, exigir `valor_de_shell_seguro("raiz", m["copia"])` (o que barra `..` também) e reprovar se for None. Testes: S13 e S14 como casos, mais `git -C` sem `Repositório:` com `;`. Dono: autor do PR (dev do `forge-check`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Não rodei a suíte, que rodou no CI (linha `ci:` acima, vermelho). Aqui rodei só as sondas S1, S2, S4, S7 a S14, o sufixo apagado, o `git -C` diferente, a linha reescrita e os legítimos. Ferramentas: leitura do código e git local; nenhuma varredura externa se aplica.
