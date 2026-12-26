---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-verde-so-com-pass
commit: 40321b9c9408c14e1cbef9553749b70ade586d3c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052-esperar-verde-so-com-pass (PR 1755, E900.158)

- ci: 40321b9c9408c14e1cbef9553749b70ade586d3c verde

afrouxamento real: não. Comparado com a develop (`be2b8b382`), toda mudança de saída medida foi de `0`, `3` ou `8` para `1`; nenhuma foi para verde.

## Achados
- A1 (recomendado) skills/esperar-estado/SKILL.md:22 · o `NF>1&&` não tem teste nem mutante: ele deixa uma linha de aviso do `gh`, sem tabulação, ao lado de um `pass` sair 0; sem ele sai 1 (medido no awk). Pela leitura, nenhum teste cai sem ele. Juntar um caso com aviso e `pass`, nos dois laços.

## Sondas

## Parecer
Aprovado. O item faz o que a etapa pede, sem sobra, em uma linha por laço.

- **Os dois laços dizem a mesma coisa?** Sim: o programa `awk` é idêntico em `SKILL.md` e `envio-longo.md`, antes e depois. A forma ficou mais simples: a lista de resultados conhecidos substitui a de falhas, e a variável que só marcava "há uma lista" saiu, porque o `pass` já responde por ela. O `o=1` junto da falha continua necessário: é o que faz falha com só linhas de espera sair 1, e não seguir pendente.
- **Os testes e os mutantes caem pelo motivo certo?** Sim. As duas listas de mutantes do diff estão verdes no CI do head. Pela leitura, cada troca devolve o defeito que a guarda barra, e o teste citado o vê na saída do laço: a volta à lista de falhas e a retirada das âncoras dão verde com resultado desconhecido; tirar a exigência do `pass` dá verde só com pulados; aceitar `cancel` dá verde com cancelado; tirar `skipping` reprova `pass` com pulado. Duas guardas (âncoras e pulado junto de `pass`) têm mutante só no laço com teto; os testes delas rodam os dois laços, então basta. Na lista anterior, mudou só o texto da linha.
- **Check pendente de verdade ainda segura o laço?** Sim, também ao lado de falha ou de resultado desconhecido. `pass` com `skipping` segue `checks:0`, e lista só com linhas de espera segue pendente.
- **O corpo do PR e o fragmento dizem o que muda?** Sim, inclusive a passagem de `3` para `1` no resultado desconhecido com só o parecer pendente. O corpo tem critério de reversão e declara o que não foi verificado; a mutação que ele deixava para o CI está verde.

## Provas
- `python3 -m unittest tests.test_esperar_estado`: 30 testes, OK.
- Comparação do `awk` da develop com o do head em 164 listas de 1 a 3 linhas (8 tipos de linha): 39 mudanças, todas para `1`; nenhuma saída do head fora da regra descrita na skill.
- Mutantes: não rodaram aqui (`bin/forge-mutante` recusou por carga da máquina); a prova é a mutação do CI.
