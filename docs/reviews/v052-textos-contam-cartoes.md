---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-textos-contam-cartoes
commit: 19033834fe5ccdb94b47001b9d922c3e6d6c7842
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a versão fecha com 20 cartões entregues (E900.1192, PR 2020)

## Parecer
**Aprovado.** Os sete textos que dizem quando a versão fecha passam a usar a unidade que o contador e o corte já usam. O número (20) e as exigências ao redor não mudam. Sem achados.

afrouxamento real: não. Só a unidade muda no texto, e o corte já conta cartões na develop desde o PR 2012. Nenhum invariante sai sem substituto, nenhuma asserção sai e há dois testes a mais. A catraca acusa porque compara o trecho literal.

- ci: 19033834fe5ccdb94b47001b9d922c3e6d6c7842 verde

Runs 52800360219 e 52802714109: as 10 partes da suíte, a instalação, a mutação da spec do diff e a conferência da catraca verdes. O check `catraca` espera o rótulo.

### Os 4 invariantes guardam a mesma força?
Sim. Comparação do `tests/config.json` inteiro, base contra head: 922 valores nos dois lados; saem e entram só os 4 trechos e os 2 motivos deles.

| Arquivo | O que segue exigido |
|---|---|
| `agents/jarvis.md` | fecha com 20, diretriz 34 |
| `skills/trabalho-em-paralelo/ritmo-e-corte.md` (2 trechos) | o título da seção e a frase do fechamento na `develop` |
| `templates/projeto/CLAUDE.md` | soma 20, sem versão por dia |

Cada trecho novo casa com o texto do seu arquivo, e a regra ligada aos dois motivos continua `R-FLUXO`. Na fixture das diretrizes, os trechos das diretrizes 21 e 34 trocam só a unidade.

Em `agents/tech-lead.md`, "marcadas quando ela soma" virou "marcadas com". O sentido é o mesmo, e "sem versão por dia" continua na frase.

### Sobra texto vigente que conta itens ou PRs?
Nos textos que o time e os projetos leem (`agents/`, `skills/`, `templates/`, `docs/regras/`, `docs/fechamento-integrador.md`), não. A busca por 20 ou vinte junto de versão, corte, marca, itens ou PRs só traz outros assuntos, como percentis e limites de lista.

Sobram dois comentários de código, em `bin/forge-fechar:132` e `bin/forge-fechar:141`, que ainda dizem "20 itens". O PR os declara fora do escopo, e o comentário da linha 135 já diz que o número são cartões. O comportamento não depende deles.

ADRs, retrospectivas e relatórios de release guardam a fala da época e ficam como estão.

### A data limite de 06/01
A fala do dono "20 cartões ou 06/01, o que vier primeiro" responde sobre uma versão só, a 0.51.4, conforme o registro do pedido. Não é regra permanente, e por isso a falta dela nos textos não é defeito.

### O que foi conferido
- `tests/test_contador_conta_cartoes.py` no head: 16 testes verdes aqui.
- A suíte e a mutação são as do CI; não rodaram aqui.
