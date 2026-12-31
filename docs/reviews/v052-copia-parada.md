---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada
commit: 601630877bf67cd228553c8a5eb5db01aabd0014
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a parada do `forge-copia` (PR 2030, revalidação do teste instável)

Delta lido, por `forge-check parecer delta`: de `e7aebb99b93eb3ca3050f15ca04b9ee9f04cba0d` a `601630877bf67cd228553c8a5eb5db01aabd0014`. São um merge da `develop` e um commit só em `tests/test_copia_parada.py`. O parecer aprovado do commit `02ab3a675a8cc4626bfa795723a22705cdcb3b48` segue valendo para o resto.

## Parecer
Aprovado. O conserto é do teste, não esconde defeito da ferramenta, e o delta não trouxe achado.

afrouxamento real: não. Nenhum código da ferramenta mudou. O teste aceita mais formas de o comando sair, mas ainda reprova o que segue vivo ou vai até o fim, que é o que ele guarda.

**O merge.** As linhas que o PR muda em `bin/`, `changelog.d/` e `tests/` são as mesmas antes e depois dele. O único arquivo que juntou os dois lados, `tests/test_testes_tocados.py`, manteve a linha do PR e a da `develop`.

**A causa bate com o código.** O filho diz o número no `preexec_fn`, antes do exec, e até lá herda o tratador de sinal da ferramenta. O SIGTERM que chega nesse intervalo sobe a exceção da parada dentro do filho, que sai por código próprio, e não pelo sinal, sem chegar a rodar o comando. A conferência antiga, posta no cenário novo, falhou nos dois casos que seguram esse intervalo e passou nos outros dois.

**Aceitar qualquer saída diferente de 0 basta.** O comando é um `sleep`: vivo, ele só termina sozinho com 0. Com a ferramenta alterada para não encerrar o comando, o teste reprovou nos quatro casos. A conferência de que a ferramenta mandou sinal ao filho continua, e a guarda declarada em `tests/mutantes/v052-copia-parada.json` para este teste está verde no CI.

**A hora.** O sinal agora parte do próprio filho, então nunca chega antes de ele existir. O caso novo, com a espera depois do número, cobre de propósito o intervalo que antes dependia da sorte.

**Provas**
- `python3 -m unittest tests.test_copia_parada.NoProcesso`: 6 testes, OK, com a máquina carregada.
- As duas sondas rodaram numa árvore descartável, a da ferramenta alterada com o `sleep` encurtado para 3 s. Sem a alteração, o mesmo `sleep` curto passou.
- Não rodado aqui: a suíte inteira e a mutação; valem as do CI.

- ci: 601630877bf67cd228553c8a5eb5db01aabd0014 verde
