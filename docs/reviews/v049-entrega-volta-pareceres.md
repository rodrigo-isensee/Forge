---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-volta-pareceres
commit: 084a63465a31e320354d8734ab44fea2d8854a4c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2143, PR 1486, conserto da E1.2137), 1.ª rodada

- ci: 084a63465a31e320354d8734ab44fea2d8854a4c verde

## Achados
- A1 (recomendado) bin/forge-check:3732 · a condição do papel autor da volta (E50.6: sem trazido e autores vazio ou com o papel do portão) agora se repete em 4 pontos (3732, 4123, 4143, 4401); um predicado único evita que uma cópia divirja das outras (cartão nas ideias).
- A2 (recomendado) bin/forge-check:3736 · nenhum teste isola o contexto do selo: o registro com X e o sha256 certos, mas publicado em outro contexto, não tem caso, e um mutante que tirasse o contexto da tupla sobreviveria (cartão nas ideias).

## Parecer
Aprovado no head 084a6346 (portão independente; o autor é outra instância do tech-lead).

- Requisito (E1.2137): `parecer_publicado_na_volta` (`bin/forge-check:3719`) ancora, nas etapas de código, o parecer cujo `commit:` é trabalho da branch e cujo texto do head está no registro do `parecer publicar` com o contexto do tipo; tipo, branch, pedido e veredito do frontmatter, veredito trocado desde o Base-sha (A10) e o papel autor da volta (E50.6) seguem como no selado. Ligado por `or` ao `parecer_ancorado` (`bin/forge-check:4395`), sem afrouxar o caminho do brief selado. Ajuda do `entrega` e fragmento do changelog atualizados.
- Falha antes, passa depois: com o `bin/forge-check` do Base-sha 106623e7, os três casos (PRs 1473, 1480, 1462) caem com `fora do declarado no brief` e `parecer não conferido ou superado`; no head, `tests/test_forge_check_entrega.py VoltaComPortaoRetomado` dá 18 OK.
- Nos três PRs reais o parecer do mesmo papel do autor ainda pede a linha `parecer conferido` (E50.6, por desenho); os testes reproduzem isso e não é defeito do conserto.
- Guardas: `forge-mutante --cobertura --base 106623e7` cobre todas as linhas de guarda do diff; `--conferir` acha os trechos no lugar; a rodada das duas specs de `tests/mutantes/v049-entrega-volta-pareceres*.json` deu 16 de 16 mortos, rc=0.
- Tamanho (H1): cerca de 27 linhas de código e um comportamento, dentro do teto. Nomes e função curta; a duplicação da condição de autor fica no A1.
- Segurança: o selo novo confia no registro de publicação da pasta de controle (M4.1) no lugar do `Revisar-sha:` selado pelo Jarvis; o mérito disso é do parecer do `security-engineer` (E1.2145, `R-SEGURANCA`), que este review não refaz.
- CI do 084a6346 verde em `gh pr checks 1486` (run 49327048381: suíte 1 a 10, instalação, bateria de passos e verificações longas, catraca da conferência), fora `bateria (espera parecer)`, pendente por desenho.
