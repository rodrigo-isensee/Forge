---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-prazo-na-linha
commit: 9ec6abf279b3beec82f41ca523da2a216a34f43f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049, prazo estourado na linha do forge-mutante (PR 1477, E1.2113)

Primeira rodada, diff inteiro de `f7e2ddec` a `9ec6abf2`: `bin/forge-mutante` (cerca de 20 linhas de código, dentro do H1), `tests/test_forge_mutante.py`, a spec `tests/mutantes/v049-mutante-prazo-na-linha.json` e o fragmento do changelog. Classe C pelo `forge-check pr v049`; sem linha `sem teste:` nem `pendente:`.

## Achados
- A1 (recomendado) bin/forge-mutante:323 · `estouro` existe só para o `par_que_nao_sobrevive` (linha 1607) seguir com None; lá o par que passa do prazo sai "sozinho sai sem veredito" sem a frase. Cartão: passar o estouro também no par, ou o `rodar` devolver sempre o sentinela e o parâmetro sair.
- A2 (recomendado) bin/forge-mutante:1572 · o prazo estourado no controle e no mutante só se distinguem pela ausência do `:linha`; quem lê a linha não sabe que foi o controle. Cartão: dizer "controle" na frase do controle.

## Parecer
Aprovado. Faz o que o cartão MUTANTE-PRAZO-SEM-MOTIVO pede, sem mais: a linha de sem veredito ganha ` · prazo de N s estourado` só no estouro, no controle e no mutante, com saída 2; sinal e executor sem registro seguem sem a frase.

Função auxiliar ao lado do `rodar`: limpa. A `motivo_sem_registro` interpreta o retorno do `rodar` (o sentinela `PRAZO_ESTOURADO`), então o lugar dela é junto dele e da constante, e não colada a `def provar(`; a coesão melhora independentemente da âncora. A âncora da guarda E1.140 de `tests/mutantes/v047-mutante-avisos-2.json` (o fim de `teste_no_commit` mais `def provar(`) segue única no head (contagem 1). A fragilidade está na âncora antiga, que prende contexto além da guarda, não na mudança; não pede ação aqui.

Controle com a frase do prazo: é o comportamento certo. O controle que estoura não é "controle vermelho" (nada falhou) e segue rotulado `sem veredito`; a frase diz a causa e a ação (subir o `--prazo` ou acelerar o teste), que é a mesma no controle e no mutante. O estado vai ao cache `Controles` como string, como os outros estados, e todos os mutantes do mesmo conjunto de testes recebem a mesma frase, o que é correto (mesmo commit, mesmos testes). Só a leitura de qual dos dois estourou pede melhoria (A2).

Leitura (regras "leitura" do `praticas.md` que alcançam o diff): nomes claros, funções pequenas, sem duplicação; R-REVIEW, R-FLUXO e R-VERIFY respeitados nos commits (Conventional Commits em português, um comportamento). Os dois commits `refactor` reescrevem código do próprio PR; aceitável.

Ferramentas, citadas sem refazer: suíte, shellcheck, plugin, catraca e neutralidade verdes no CI do head (run 49249078596, `headSha` 9ec6abf2, conclusão success); `bateria (espera parecer)` pendente por definição.

Rodado por mim, na minha cópia: os dois testes mudados (`Execucao.test_teste_que_estoura_o_prazo_sai_2_sem_veredito` e `Execucao.test_processo_que_cai_e_sem_veredito_nunca_morreu_e_os_outros_seguem`) verdes; `bin/forge-mutante tests/mutantes/v049-mutante-prazo-na-linha.json --prazo 120`: os cinco declarados morreram (guardas em `bin/forge-mutante` 343, 1561, 355, 355 e 1582); `bin/forge-mutante --cobertura --base f7e2ddec`: as três guardas do diff cobertas. Mutante à mão meu, fora da spec: sem a linha que soma a frase ao aviso do controle (1572), o teste do prazo falha na asserção do controle; restaurado byte a byte.

- ci: 9ec6abf279b3beec82f41ca523da2a216a34f43f verde
