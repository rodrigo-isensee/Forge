---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-pareceres-envio-unico
commit: f85e8acfb793faaafdcaab5f5af4c666e15386ae
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, PR 1732 (volta da E900.27, parecer da E900.35)

Gatilhos: controles do Forge (envio de parecer, `R-REVIEW` e `R-VERIFY`)

afrouxamento real: não. O delta só acrescenta recusas ao comando e deixa o envio literal. `bin/forge_pareceres.py`, `bin/forge-check` e os hooks não mudam, e o comando continua sem publicar, gravar status ou decidir aprovação.

Delta lido: `8e3eb740d..f85e8acfb` (o comando, a receita, os testes, a spec de mutantes e o fragmento do changelog).

## Achados

## Sondas

## Estado dos achados anteriores
- **A1 (bloqueante): fechado.** `bin/forge-enviar-pareceres:90` recusa a raiz com mudança no índice antes de juntar. A sonda S1, refeita, dá rc=1, nenhum envio, e o arquivo e o índice ficam iguais. O mesmo resultado sai com arquivo versionado mudado, `git add -N`, remoção só no índice, troca só de modo e arquivo ignorado posto à força. O teste novo cobre arquivo novo, mudado e `git add -N`.
- **A2 (recomendado): fechado.** `bin/forge-enviar-pareceres:99` leva as opções antes de `--`, sem etiquetas, e a ref completa dos dois lados; a mensagem da linha 103 mostra o mesmo comando. Nas sondas, branch com nome que parece opção ou refspec vai para a ref de mesmo nome, e a outra branch não anda. Etiqueta local, refspec, remoto padrão e `push.default` postos na configuração da raiz não mudam o que chega ao remoto; com o espelhamento ligado, o envio é recusado.
- **A3 (recomendado): fechado.** `bin/forge-enviar-pareceres:54` só aceita `<pedido>.md` ou o nome da branch. Outro pedido, arquivo de atributos, modelo e pasta de aceites são recusados; o nome da branch passa.

## As perguntas do brief
- **Autoria do parecer:** mantida. O texto tem de ser o publicado pelo papel neste head (`:81-84`).
- **Um documento por commit:** mantida e mais estreita: agora o nome do documento também é conferido (`:48-55`).
- **Um veredito por commit de código:** mantida. O status vale só no head atual, a falta de um parecer recusa tudo (`:85-88`), e duas cópias do mesmo tipo também (`:78`).
- **Conferência antes do envio:** mantida. O envio é um `git push` comum, sem opção que pule o pre-push.
- **Nome de cópia ou de branch vira comando?** Não. Nada passa por shell, e a branch entra no envio só como ref completa, depois de `--`.

## Provas e ferramentas
- Rodado aqui: `tests/test_pareceres_envio_unico.py` (23 testes, OK) e 18 sondas locais, sem rede.
- Mutação e suíte: só no CI, verdes no head revisado.
- Não verificado: o uso num PR real.
- Riscos aceitos: nenhum.

- ci: f85e8acfb793faaafdcaab5f5af4c666e15386ae verde
