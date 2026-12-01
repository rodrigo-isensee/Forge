---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p5-stacks
commit: 31f63e3a654a0d661c14c67d7ddcd2e2677ddaab
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048, seção Entrega nas stacks (PR 1121, BP15 P5, revalidação da volta 1, E14.1222)

Delta lido (`forge-check parecer delta`, e59b6164..31f63e3a): no domínio, `stacks/node-react/pronto.md` e `stacks/python/pronto.md` (linhas `- Flag:` e `- Uso:`); fora do domínio e conferido só como prova, `tests/test_stacks_entrega.py`. A rodada anterior (reprovada) fica no git.

- ci: 31f63e3a654a0d661c14c67d7ddcd2e2677ddaab verde

Gatilhos: dados-pessoais (receita do evento de uso nas stacks), custo (serviço hospedado por padrão).

## Estado dos achados anteriores
- A1 corrigido: `stacks/node-react/pronto.md:32` manda o evento a um log próprio, `pino({ base: null, timestamp: false })`. Pela fonte do pino, `base: null` tira pid e máquina e `timestamp: false` tira a hora. Também proíbe o logger filho da requisição (sem o id). Fica coerente com `uso.md:28`.
- A2 corrigido: `stacks/python/pronto.md:32` usa `logging.getLogger("uso")` com `propagate = False` e um handler só dele. O formatador emite só os campos permitidos, sem hora do envelope, pid, máquina nem o filtro de contexto da requisição. Sem propagação, nem o handler nem o filtro da raiz se aplicam.
- A3 corrigido: a linha 31 das duas stacks aceita só os valores esperados (`true` e `false` exatos, ou o tipo do padrão). Qualquer outro valor, chave ausente ou erro de leitura dá o padrão, com aviso no log. Fica coerente com `feature-flags.md:7`.

Testes: `LINHAS["Uso"]` exige os seis campos, "log próprio", "sem hora do envelope" e "requisição", e `LINHAS["Flag"]` exige "valores esperados". Cada trecho tem um caso que reprova sem ele. `python3 -m unittest tests.test_stacks_entrega` na cópia deu 19 testes OK. A suíte inteira está no CI acima (workflow CI, run 46757974743, `success`, headSha 31f63e3a).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git, `gh` (checks e run), `unittest`, `forge-check parecer delta`. Fora do PATH (lacuna já registrada): o varredor de segredos dedicado, o de dependências, o SAST e os analisadores de workflow. O delta é só texto e teste, sem dependência nem workflow novo.
