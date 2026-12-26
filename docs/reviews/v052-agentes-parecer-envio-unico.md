---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-agentes-parecer-envio-unico
commit: 46cd36696a36c8eaff88e8c71c134f423ad8c2d0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052-agentes-parecer-envio-unico (PR 1783, E900.287)

- ci: 46cd36696a36c8eaff88e8c71c134f423ad8c2d0 verde

afrouxamento real: não. Comparado com a develop (`b1176a7f2`), publicar antes do commit, levar só o parecer no commit e "parecer só na árvore não vale" (nos três agentes que já traziam a frase) continuam; muda só quem envia, como a receita já mandava. O teto de caracteres não mudou.

## Achados
- A1 (recomendado) tests/test_agentes_envio_de_parecer.py:8 · a expressão só reconhece "envie", "enviar" e "envia": uma linha do parecer que mantenha a parada no commit e acrescente `git push origin <branch>` passa no teste (medido na expressão). Incluir `git push` na busca e um mutante.

## Parecer
Aprovado. O item faz o que a etapa pede, sem sobra: uma linha por agente, mais uma troca no `qa-engineer`, com teste e lista de mutantes.

- **Os quatro agentes dizem o mesmo que a receita?** Sim, no passo do revisor: publicar, commitar só o parecer, parar no commit e relatar a cópia. Os quatro citam a receita pelo caminho, e é só nela que está a exceção (parecer sozinho na rodada, ou junção recusada). Não repeti-la é aceitável: o agente manda ler a receita, e o texto tem uma fonte só.
- **As trocas para caber no teto mudaram algum sentido?** Não.
  - "depois de publicá-lo (`forge-check parecer publicar`)" por "após `forge-check parecer publicar`": mesma ordem, mesmo comando.
  - "quando você o escreve" por "se você o escreve", no `security-engineer`: mesma condição para o modelo de ameaças; o limite a `docs/security/` e a exclusão dos aceites seguem iguais.
  - "é achado seu" por "é achado", no `qa-engineer`: a frase está na instrução do próprio QA, sobre o que ele roda e registra; guarda sem mutante continua sendo achado que ele aponta. O "seu" não dava dono nem gravidade.
- **Teste e mutantes:** o teste lê o texto dos agentes, o que serve aqui, porque o entregável é o texto. Os mutantes cobrem a volta do envio em cada agente, o envio ao lado da parada, a falta da parada e a falta da citação da receita.
- **Corpo do PR e fragmento:** descrevem o que muda, trazem medida e critério de reversão e declaram o que não foi verificado; a mutação que ficou para o CI está verde.

## Provas
- `gh pr checks 1783`, rodada 51858136321: suíte (10 partes), instalação, verificações longas e mutação das specs do diff em `pass`; nada pendente nem vermelho.
- `python3 -m unittest tests.test_agentes_envio_de_parecer`: 4 testes, OK.
- `python3 -m unittest tests.test_orcamento_instrucao`: 11 testes, OK.
- Mutantes: não rodaram aqui; a prova é a mutação do CI.
