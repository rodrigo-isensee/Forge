---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-parecer-atalho-do-forge
commit: ab855d0200bfb5898d3a892903dc1799d0d7e323
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v052, E900.591 (PR 1923)

## Parecer
Aprovado. No `gh pr ready` e no `gh pr merge`, o aprovado gravado só dispensa a conferência quando a cópia, a sessão e o destino do `gh` são do Forge; nos outros casos a conferência inteira decide.

- ci: ab855d0200bfb5898d3a892903dc1799d0d7e323 verde

afrouxamento real: não. A condição que libera pelo gravado ganhou exigências e não perdeu nenhuma; o reprovado gravado segue recusando em todo lugar e o `gh pr create` não muda. O `slug` passa a ignorar a consulta e o fragmento da URL, e o comando segue para a conferência. Nenhuma asserção saiu dos testes antigos.

O que foi conferido:

- **`no_forge`:** exige clone do Forge filho direto da área, pelo caminho real, sessão num clone do Forge e destino no Forge. O destino vem por último, porque roda git. No clone real desta revisão, com a sessão do Forge e o destino dado como do Forge, a condição vale; na cópia principal, não vale, como a documentação diz.
- **`versao_no_git`:** olha o commit conferido e a base, sem substituição de objetos; base que não se resolve e git que falha levam à conferência.
- **`destino_do_gh` e `repos_citados`:** todo repositório citado conta, também em grupo de opções curtas e por lançador, e o valor de outra opção não conta. Sem nenhum citado, valem todos os remotos da cópia. O que o hook não lê vai à conferência.
- **Merge normal do Forge:** segue no atalho, só lendo, dentro do prazo de produção (`NoForge` e `tests/test_pr_hook_rapido.py`). Quando o atalho não vale no clone do Forge, o prazo vencido diz de onde rodar o `gh`.
- **Testes e specs antigas:** quatro mutantes só acompanham o texto novo do código; dois ids repetidos mudaram de nome e por isso saíram do `LEGADO`; a isenta retirada era do filtro que já tinha ido para `textos_da_arvore`, e o único trecho igual que resta em `bin/forge-check` é o de outra função, sem relação com ela. Os testes antigos passaram a montar o clone na área de uma casa fictícia, o necessário para a condição nova.
- **Tamanho:** 86 linhas somadas e 15 retiradas em `hooks/parecer.py`, o único arquivo de código. Cabe no teto por item e é um comportamento só: as três leituras formam uma condição única, e separá-las deixaria a promessa pela metade.

Prova rodada: `python3 -m unittest tests.test_parecer_atalho_do_forge`, 27 testes, OK. A suíte e as nove specs de mutação são as do CI do `commit:`, verdes; pendentes só os checks que esperam o parecer e o rótulo.
