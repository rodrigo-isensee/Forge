---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-pareceres-envio-unico
commit: 8e3eb740d17ef51ee89d6dbdf798a481357f9a1b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, PR 1732 (E900.14, parecer da E900.20)

## Achados
- A1 (recomendado) bin/forge-check:12017 · O brief de portão ainda manda `git push origin <branch>`, e `agents/tech-lead.md:18`, `agents/qa-engineer.md:19`, `agents/security-engineer.md:16` e `agents/devops-engineer.md:18` dizem "e envie"; a receita nova diz para parar no commit. Alinhe os textos, senão a métrica não cai.
- A2 (recomendado) bin/forge-enviar-pareceres:74 · Duas cópias do mesmo tipo: o dicionário guarda só a última, e a outra some sem aviso (visto por leitura). Recuse o tipo repetido, com teste.
- A3 (recomendado) skills/briefs-e-conferencia/envio-de-parecer.md:12 · Diga que o sha do commit na cópia do revisor não serve para o `parecer conferido`, porque a junção pode trocá-lo; hoje isso só se deduz de "cita o sha que ele imprime".

## Sondas

## Parecer
Aprovado. O comando faz o que a E900.14 pede: junta os pareceres publicados e envia uma vez, conferindo tudo antes da junção.

afrouxamento real: não. `bin/forge_pareceres.py`, `bin/forge-check` e os hooks não mudam. O comando não publica, não grava status nem decide aprovação. Ele só envia commits que tocam um documento de parecer, com o texto publicado pelo papel, sobre o head atual do PR, por `git push` comum e com o pre-push. O `forge-check pr` confere depois, como antes.

### O arquivo novo é o caminho certo?
Sim, aceito o desenho.
- `bin/forge_pareceres.py` não serve como comando: o hook `conformidade` recusa rodá-lo como programa (M10.1), e abrir exceção ali mudaria uma trava.
- Importar o módulo já é prática da casa (`bin/forge-vigia`). O comando reusa `vigentes`, `pr_aberto`, `statuses_de`, `e_parecer` e `normalizar`, sem copiar regra.
- Um subcomando do `forge-check` poria junção e envio numa ferramenta de conferência. O arquivo próprio tem 117 linhas, um comportamento só e reversão simples: apagar o arquivo e reverter a linha da receita.

### A receita bate com o comando?
Sim, incluídos os shas.
- O `cherry-pick --ff` mantém o sha do primeiro commit da ordem e cria outro para os seguintes. O comando lê os shas depois da junção (`rev-list` do head antigo ao novo) e imprime `<contexto> commit=<sha>`. A receita manda o `parecer conferido` citar esse sha, que é o que fica na branch.
- O texto do parecer não muda na junção, só o commit. O autor e a mensagem de cada papel ficam.
- A recusa antes do envio deixa a branch no head de antes, e a receita dá a saída: um envio por vez. Se só o envio falha, os commits ficam juntados, e a mensagem do comando diz o que falta.
- O que não bate está fora da receita: o brief gerado e os agentes de portão ainda pedem o envio individual (A1). Não bloqueia: seguir o texto antigo dá o fluxo de hoje, um envio por parecer, sem furar portão.

### O que conferi
- Li o diff inteiro e as funções importadas de `bin/forge_pareceres.py`.
- Rodei `tests/test_pareceres_envio_unico.py`: 18 testes, todos verdes. Eles cobrem os ramos de recusa, a volta ao head quando a junção falha e o envio barrado pelo pre-push.
- Mutação: não rodei aqui; os três jobs das specs do diff estão verdes no CI.
- Não verificado: o uso num PR real; os testes usam `gh` falso e um repositório nu local.

- ci: 8e3eb740d17ef51ee89d6dbdf798a481357f9a1b verde
