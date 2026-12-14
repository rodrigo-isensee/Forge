---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-volta-pareceres
commit: 084a63465a31e320354d8734ab44fea2d8854a4c
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1486, E1.2145)

Escopo: a guarda nova `parecer_publicado_na_volta` (bin/forge-check:3719) e a chamada em `linhas_de_entrega` (bin/forge-check:4395), no head 084a6346 (base 106623e7). CI do head verde (todas as suítes, instalação e baterias, fora a espera do parecer).

## Gatilhos
Gatilhos: controle do Forge (conferência de entrega que isenta parecer de portão do escopo do autor)

O que a guarda segura, provado nas sondas: parecer sem publicação no registro não ancora; texto mudado depois de publicar não ancora (o sha256 do texto normalizado do head entra no selo); o veredito do frontmatter não troca sobre o mesmo `commit:` (o selo amarra o texto, e o `veredito_trocado` lê as versões da pasta). A troca de veredito por `\r` no fechamento do frontmatter (o hash ignora a troca, o parser não) fica fechada, mas só pelo `veredito_trocado` (A2).

O que não segura: o selo não amarra o nome do arquivo nem exige que o `commit:` seja a rodada mais nova do portão. Um parecer aprovado e publicado de uma rodada anterior (X2), superado por um reprovado publicado do portão sobre X3, copiado pelo autor para outro nome da pasta, sai `escopo: ok (anexo do portão ...)` e a entrega fecha com rc 0 (S1). Sem o PR, o mesmo arquivo sai `fora do declarado` (X2 não é Revisar-sha de brief selado). O merge segue barrado pelo status do portão e pelos divergentes do `pr`, mas a conferência de entrega, que é o controle desta etapa, certifica como do portão um parecer de outro veredito: é o requisito do brief (E1.2145).

## Achados
- A1 (bloqueante) bin/forge-check:3742 · o selo não amarra o nome nem a rodada: o aprovado publicado de X2 copiado pelo autor para outro arquivo da pasta, com o reprovado publicado de X3 no original, ancora como anexo do portão e a entrega sai rc 0 (S1). Recuse o x superado por outro parecer da pasta da branch.
- A2 (recomendado) bin/forge-check:3726 · não explorável: o frontmatter sai do texto bruto e o selo do normalizado; com `\r` antes do `---` de fechamento uma linha do corpo troca o veredito lido, e só o veredito_trocado (git em modo texto) fecha (S2). Leia o frontmatter do mesmo texto normalizado que vai ao hash.

## Sondas
- S1 · X2 aprovado publicado em x.md; código X3; reprovado publicado de X3 em x.md; autor copia o texto de X2 para y.md; entrega --etapa codigo · espera: rc 1, y.md fora · obtido: rc 0, `escopo: ok (anexo do portão: parecer de qa da própria branch)` para x.md e y.md
- S2 · reprovado publicado de X2 com a linha `parecer: aprovado` no corpo; autor commita o texto com `\r` no lugar do `\n` antes do `---` · espera: guarda False · obtido: frontmatter lido `parecer: aprovado`, guarda False só pelo veredito_trocado

## Detalhe dos achados
**A1.** Evidência: bin/forge-check:3730-3742; o selo é `(x, contexto, sha256)` e o registro (bin/forge_pareceres.py:102) não guarda o caminho; o `veredito_trocado` só compara versões com o mesmo `commit:`, e o `reprovados_escondidos` não dispara porque o reprovado de X3 segue no arquivo original. Caminho: o agente autor da volta (instância de código) commita na branch a cópia do texto aprovado antigo, publicado de verdade, com outro nome; a conferência isenta o arquivo e registra a entrega. Severidade: média (controle de entrega certifica parecer superado; o merge ainda barra pelo status e pelo `pareceres_divergentes` do `pr`). Correção mínima: na guarda, devolver False quando alguma versão da pasta do tipo em `base_sha..head` (as mesmas do `veredito_trocado`), com a mesma `branch:`, cita um `commit:` de que x é ancestral próprio (o portão revisou depois de x); e o teste da S1 em `VoltaComPortaoRetomado`. Esforço: P. Dono: o autor do PR (instância de código do v049).

**A2.** Evidência: bin/forge-check:3726 (frontmatter pelo `ler_frontmatter` do texto bruto, que parte só em `\n` e deixa a chave repetida sobrescrever) contra bin/forge-check:3734 (hash do `normalizar`, que troca `\r` por `\n`). Não explorável hoje: a versão do portão commitada fica na história e, mesmo sem ela, o `veredito_trocado` lê a própria versão do autor pelo `git` em modo texto (que normaliza o `\r`) e vê o veredito publicado. Correção mínima: `ler_frontmatter(pareceres.normalizar(texto))` com o mesmo texto do selo. Esforço: P. Dono: o autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas rodadas pela fixture `VoltaComPortaoRetomado` do próprio PR, num arquivo fora do repositório. Fora do delta (vai como cartão, não bloqueia): o registro `pareceres-publicados.jsonl` é a única âncora da guarda, sem conferir o status no GitHub como o `vigentes` faz (CONTROLE-RUN-GRAFIA), e a pasta de controle é gravável pelo Bash do sandbox. Sem gitleaks/semgrep no escopo: o delta é lógica de conferência, sem segredo nem dependência.
